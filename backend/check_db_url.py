import os

os.environ["DATABASE_URL"] = (
    "postgresql://perfumes_eye:localdev123@localhost:5432/perfumes_eye_test_empty"
)

from app.core.config import settings

print(repr(settings.DATABASE_URL))
