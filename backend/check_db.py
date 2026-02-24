from sqlalchemy import create_engine, text
from app.core.config import settings

engine = create_engine(settings.get_database_url)
with engine.connect() as conn:
    print("--- Tenants ---")
    res = conn.execute(text("SELECT id, name FROM tenants"))
    for row in res:
        print(row)
    
    print("\n--- Documents ---")
    res = conn.execute(text("SELECT id, filename, tenant_id FROM documents"))
    for row in res:
        print(row)
