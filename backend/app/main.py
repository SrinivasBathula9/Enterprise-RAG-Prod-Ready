import sys
import os
from pathlib import Path

# Add the parent directory of 'app' to sys.path
sys.path.append(str(Path(__file__).resolve().parent.parent))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.logging import logger

from app.db.session import Base, engine, SessionLocal
from sqlalchemy import text
from app.models import Tenant, User, Document, AuditLog
from app.api.endpoints import chat, documents
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

# Create tables
Base.metadata.create_all(bind=engine)

# Database Self-Healing: Ensure thread_id column exists
try:
    with engine.connect() as conn:
        conn.execute(text("ALTER TABLE audit_logs ADD COLUMN IF NOT EXISTS thread_id VARCHAR"))
        conn.commit()
        print("--- Database schema synchronized: thread_id verified ---")
except Exception as e:
    print(f"--- Database Schema Note: {e} ---")

# Seed default data if it doesn't exist
db = SessionLocal()
try:
    tenant = db.query(Tenant).filter(Tenant.id == "default-tenant").first()
    if not tenant:
        tenant = Tenant(id="default-tenant", name="Default Tenant")
        db.add(tenant)
        db.commit()
    
    if not db.query(User).filter(User.id == "default-user").first():
        default_user = User(
            id="default-user",
            email="admin@example.com",
            hashed_password="hashed_password", # Dummy
            tenant_id="default-tenant"
        )
        db.add(default_user)
        db.commit()
finally:
    db.close()

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json"
)

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    print(f"--- VALIDATION ERROR ---")
    print(f"Body: {exc.body}")
    print(f"Errors: {exc.errors()}")
    return JSONResponse(
        status_code=422,
        content={"detail": exc.errors(), "body": exc.body},
    )

app.include_router(chat.router, prefix=f"{settings.API_V1_STR}/chat", tags=["chat"])
app.include_router(documents.router, prefix=f"{settings.API_V1_STR}/documents", tags=["documents"])

# Set all CORS enabled origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {"message": "Enterprise RAG API is running"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
