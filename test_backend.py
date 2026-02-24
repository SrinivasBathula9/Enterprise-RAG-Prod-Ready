import sys
import os

# Add the current directory to sys.path
sys.path.append(os.path.join(os.getcwd(), "backend"))

try:
    from app.core.config import settings
    from app.core.logging import logger
    from app.db.session import Base, get_db
    from app.models.tenant import Tenant
    from app.models.user import User
    from app.models.document import Document
    from app.ingestion.processor import processor
    from app.ingestion.vector_store import vector_store
    from app.agents.graph import agent_app
    from app.services.retrieval import retrieval_service
    print("SUCCESS: All backend modules imported successfully.")
except Exception as e:
    print(f"ERROR: Backend import failed: {e}")
    sys.exit(1)
