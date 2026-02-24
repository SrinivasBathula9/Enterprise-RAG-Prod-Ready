from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
import json
from app.db.session import get_db
from app.agents.graph import agent_app
from langchain_core.messages import HumanMessage, ToolMessage
from pydantic import BaseModel
import time
from app.models.audit_log import AuditLog

router = APIRouter()

class ChatRequest(BaseModel):
    message: str
    tenant_id: str = "default-tenant"
    user_id: str = "default-user"
    thread_id: str = "default-thread"
    stream: bool = False

async def event_generator(inputs, config, request, db):
    full_response = ""
    sources = []
    start_time = time.time()
    
    try:
        async for event in agent_app.astream_events(inputs, config=config, version="v2"):
            kind = event["event"]
            
            if kind == "on_chat_model_stream":
                content = event["data"]["chunk"].content
                if content:
                    full_response += content
                    yield f"data: {json.dumps({'type': 'token', 'content': content})}\n\n"
            
            elif kind == "on_tool_start":
                yield f"data: {json.dumps({'type': 'tool_start', 'tool': event['name']})}\n\n"
                
            elif kind == "on_tool_end":
                output_content = str(event["data"]["output"])
                source_item = {
                    "tool": event["name"],
                    "content": output_content
                }
                sources.append(source_item)
                yield f"data: {json.dumps({'type': 'source_data', 'source': source_item})}\n\n"
                yield f"data: {json.dumps({'type': 'tool_end', 'tool': event['name']})}\n\n"

        # End of stream logging
        end_time = time.time()
        latency_ms = (end_time - start_time) * 1000
        
        print(f"--- Finalizing Session Persistence | Thread: {request.thread_id} ---")
        audit_entry = AuditLog(
            tenant_id=request.tenant_id,
            user_id=request.user_id,
            thread_id=request.thread_id,
            query=request.message,
            response=full_response[:1000],
            retrieved_sources=sources,
            latency_ms=latency_ms
        )
        db.add(audit_entry)
        db.commit()
        print(f"--- Session Saved Successfully | Latency: {latency_ms:.2f}ms ---")
        
        yield f"data: {json.dumps({'type': 'final', 'latency_ms': latency_ms})}\n\n"
    except Exception as e:
        yield f"data: {json.dumps({'type': 'error', 'content': str(e)})}\n\n"

@router.get("/sessions")
async def get_sessions(tenant_id: str, db: Session = Depends(get_db)):
    """Fetch unique chat sessions for a tenant."""
    from sqlalchemy import func
    sessions = db.query(
        AuditLog.thread_id,
        func.min(AuditLog.query).label("first_query"),
        func.max(AuditLog.created_at).label("last_active")
    ).filter(
        AuditLog.tenant_id == tenant_id,
        AuditLog.thread_id.isnot(None) # Filter out legacy logs without thread_id
    ).group_by(AuditLog.thread_id).order_by(func.max(AuditLog.created_at).desc()).limit(20).all()
    
    print(f"--- Found {len(sessions)} sessions for tenant {tenant_id} ---")
    
    return [
        {"thread_id": s.thread_id, "title": s.first_query[:50] + "...", "updated_at": s.last_active}
        for s in sessions
    ]

@router.get("/sessions/{thread_id}")
async def get_session_history(thread_id: str, db: Session = Depends(get_db)):
    """Fetch all messages for a specific chat session."""
    logs = db.query(AuditLog).filter(AuditLog.thread_id == thread_id).order_by(AuditLog.created_at.asc()).all()
    
    messages = []
    for log in logs:
        messages.append({"role": "user", "content": log.query})
        messages.append({
            "role": "assistant", 
            "content": log.response,
            "sources": log.retrieved_sources
        })
    return {"messages": messages}

@router.post("/")
async def chat(request: ChatRequest, db: Session = Depends(get_db)):
    # Initial state
    inputs = {
        "messages": [HumanMessage(content=request.message)],
        "tenant_id": request.tenant_id,
        "user_id": request.user_id
    }
    # Run the agent with a thread_id for persistence
    config = {"configurable": {"thread_id": request.thread_id}}
    
    if request.stream:
        return StreamingResponse(
            event_generator(inputs, config, request, db),
            media_type="text/event-stream"
        )

    try:
        start_time = time.time()
        
        output = await agent_app.ainvoke(inputs, config=config)
        
        end_time = time.time()
        latency_ms = (end_time - start_time) * 1000
        
        response_content = output["messages"][-1].content
        
        # Extract sources from ToolMessages
        sources = []
        for msg in output["messages"]:
            if isinstance(msg, ToolMessage):
                sources.append({
                    "tool": msg.name,
                    "content": msg.content[:200] + "..." if len(msg.content) > 200 else msg.content
                })

        # Save to Audit Log
        audit_entry = AuditLog(
            tenant_id=request.tenant_id,
            user_id=request.user_id,
            thread_id=request.thread_id,
            query=request.message,
            response=response_content[:1000], # Truncate if too long for preview
            retrieved_sources=sources,
            latency_ms=latency_ms
        )
        db.add(audit_entry)
        db.commit()

        return {"response": response_content, "latency_ms": latency_ms}
    except Exception as e:
        import traceback
        error_msg = f"Error: {str(e)}\n{traceback.format_exc()}"
        print(error_msg)
        raise HTTPException(status_code=500, detail=error_msg)
