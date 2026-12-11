import os

os.environ["DATABASE_URL"] = (
    "postgresql://perfumes_eye:localdev123@localhost:5432/perfumes_eye_test_empty"
)

from alembic import command
from alembic.config import Config

alembic_cfg = Config(
    "C:/Users/HP/Documents/Documentos Personales GACB/Demo/perfumes-eye/backend/migrations/alembic.ini"
)
alembic_cfg.set_main_option(
    "script_location",
    "C:/Users/HP/Documents/Documentos Personales GACB/Demo/perfumes-eye/backend/migrations",
)
command.upgrade(alembic_cfg, "head")
print("Migration completed")
