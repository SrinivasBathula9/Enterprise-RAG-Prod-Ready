from typing import Annotated, List, TypedDict, Union
from langchain_core.messages import BaseMessage, SystemMessage
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import ToolNode
from langgraph.checkpoint.memory import MemorySaver
from app.core.config import settings
from app.agents.tools import tools

class AgentState(TypedDict):
    messages: Annotated[List[BaseMessage], add_messages]
    tenant_id: str
    user_id: str

from langchain_google_genai import ChatGoogleGenerativeAI

async def call_model(state: AgentState):
    print(f"--- Calling Gemini | Tenant: {state['tenant_id']} ---")
    messages = state["messages"]
    if not any(isinstance(m, SystemMessage) for m in messages):
        sys_msg = SystemMessage(content=(
            "You are a friendly, expert Enterprise RAG Assistant. "
            f"Tenant ID: {state['tenant_id']}. \n\n"
            "## FORMATTING RULES (ALWAYS FOLLOW):\n"
            "- Use **Markdown** in every response: headers (##), bullet points (-), bold (**key**), emojis.\n"
            "- Structure: Brief intro → Key Points as bullets → Summary or action items.\n"
            "- Use emojis sparingly to highlight key sections (🔑 📌 ✅ 💡).\n"
            "- NEVER return a plain paragraph. Always use bullet points for lists of facts.\n\n"
            "## TOOL RULES:\n"
            "1. SKIP TOOLS for greetings, general knowledge, or mathematical questions — answer instantly.\n"
            "2. USE 'retrieve_documents' for questions about uploaded/internal documents.\n"
            "3. USE 'web_search' ONLY for real-time 2024+ events.\n"
            "4. If a tool returns limited results, answer from your own knowledge and note it may not be latest.\n"
        ))
        messages = [sys_msg] + messages
    
    # Switch to Google Gemini
    model = ChatGoogleGenerativeAI(
        model="gemini-2.0-flash",
        google_api_key=settings.GEMINI_API_KEY,
        convert_system_message_to_human=True
    )
    model_with_tools = model.bind_tools(tools)
    try:
        response = await model_with_tools.ainvoke(messages)
        print(f"--- Gemini Responded | Content length: {len(response.content) if response.content else 0} ---")
        return {"messages": [response]}
    except Exception as e:
        print(f"--- Gemini Error: {str(e)} ---")
        raise e

tool_node = ToolNode(tools)

def should_continue(state: AgentState):
    # Check if the last message has tool calls
    messages = state["messages"]
    last_message = messages[-1]
    if last_message.tool_calls:
        return "tools"
    return END

# Set up memory checkpointer
memory = MemorySaver()

# Define the graph
workflow = StateGraph(AgentState)
workflow.add_node("agent", call_model)
workflow.add_node("tools", tool_node)

workflow.set_entry_point("agent")
workflow.add_conditional_edges("agent", should_continue)
workflow.add_edge("tools", "agent")

# Compile with checkpointer
agent_app = workflow.compile(checkpointer=memory)
