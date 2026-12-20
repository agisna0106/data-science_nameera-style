from sqlalchemy import inspect
from src.database.connection import engine

inspector = inspect(engine)

tables = inspector.get_table_names()

print("\n=== NAMEERA STYLE DATABASE ===")

for table in tables:
    print(f"[OK] {table}")

print(f"\nTotal tables: {len(tables)}")