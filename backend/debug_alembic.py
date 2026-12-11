import os

os.environ["DATABASE_URL"] = (
    "postgresql://perfumes_eye:localdev123@localhost:5432/perfumes_eye_test_empty"
)

from alembic import command
from alembic.config import Config

alembic_cfg = Config("migrations/alembic.ini")
print(f"Config file: {alembic_cfg.config_file_name}")
print(f"Script location: {alembic_cfg.get_main_option('script_location')}")
print(f"sqlalchemy.url from ini: {alembic_cfg.get_main_option('sqlalchemy.url')}")

# Now load the env.py to see what it sets
import sys

sys.path.insert(0, "C:/Users/HP/Documents/Documentos Personales GACB/Demo/perfumes-eye/backend")
from app.core.config import settings

print(f"settings.DATABASE_URL: {repr(settings.DATABASE_URL)}")

# Manually set the sqlalchemy.url
alembic_cfg.set_main_option("sqlalchemy.url", settings.DATABASE_URL)
print(f"sqlalchemy.url after override: {repr(alembic_cfg.get_main_option('sqlalchemy.url'))}")

# Now run upgrade
command.upgrade(alembic_cfg, "head")
print("Migration completed")
