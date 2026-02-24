import sys
import os
from pathlib import Path

# Add backend to path
sys.path.append(str(Path(__file__).resolve().parent))

from app.core.config import settings

print(f"POSTGRES_USER: {settings.POSTGRES_USER}")
print(f"POSTGRES_PASSWORD: {settings.POSTGRES_PASSWORD}")
print(f"DATABASE_URL: {settings.get_database_url}")
