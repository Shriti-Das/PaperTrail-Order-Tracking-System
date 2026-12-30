
from sqlalchemy import inspect
from backend.database import engine


inspector = inspect(engine)

tables = inspector.get_table_names()

print("Tables available in PaperTrail:")

for table in tables:
    print("-", table)
