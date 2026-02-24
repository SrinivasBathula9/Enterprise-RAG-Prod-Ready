from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.document import Document
from app.ingestion.processor import processor
from app.ingestion.loaders import IngestionLoader
from app.ingestion.vector_store import vector_store
from langchain_huggingface import HuggingFaceEmbeddings
from qdrant_client.http import models
import uuid
import os
import tempfile
import traceback

router = APIRouter()

@router.post("/upload")
async def upload_document(
    tenant_id: str,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    # 1. Save metadata to Postgres
    db_doc = Document(
        filename=file.filename,
        content_type=file.content_type,
        tenant_id=tenant_id,
        status="processing"
    )
    db.add(db_doc)
    db.commit()
    db.refresh(db_doc)

    temp_path = None
    try:
        # 2. Save to temp file for processing
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file.filename)[1]) as tmp:
            content = await file.read()
            tmp.write(content)
            temp_path = tmp.name

        print(f"--- Processing document: {file.filename} (Temp: {temp_path}) ---")
        
        # 3. Load and Chunk
        loaded_docs = IngestionLoader.load_file(temp_path)
        all_chunks = []
        for doc in loaded_docs:
            chunks = processor.process_text(
                doc.page_content, 
                metadata={**doc.metadata, "tenant_id": tenant_id, "doc_id": db_doc.id}
            )
            all_chunks.extend(chunks)

        print(f"--- Created {len(all_chunks)} chunks ---")

        # 4. Upsert to Vector Store
        embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        points = []
        for i, chunk in enumerate(all_chunks):
            vector = embeddings.embed_query(chunk.page_content)
            points.append(models.PointStruct(
                id=str(uuid.uuid4()),
                vector=vector,
                payload={
                    "content": chunk.page_content,
                    "metadata": chunk.metadata
                }
            ))

        vector_store.upsert_documents(collection_name="enterprise_rag_docs", points=points)
        print(f"--- Successfully indexed {len(points)} points in Qdrant ---")
        
        db_doc.status = "indexed"
        db.commit()
        return {"id": db_doc.id, "status": "indexed", "chunks": len(all_chunks)}

    except Exception as e:
        print(f"--- Error indexing document: {str(e)} ---")
        print(traceback.format_exc())
        db_doc.status = "error"
        db.commit()
        raise HTTPException(status_code=500, detail=f"Indexing failed: {str(e)}")
    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)
