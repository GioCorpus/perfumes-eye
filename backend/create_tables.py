import sys

from sqlalchemy import inspect

sys.path.insert(0, ".")

# Import models first to register them with Base.metadata
from app.db.session import Base, get_engine

# Use SQLite for table creation
engine = get_engine("sqlite:///./alembic_dev.db")
Base.metadata.create_all(engine)
print("Tables created successfully")

# Verify tables
inspector = inspect(engine)
tables = inspector.get_table_names()
print(f"Tables: {tables}")
