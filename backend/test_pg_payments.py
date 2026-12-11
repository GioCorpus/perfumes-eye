import os

os.environ["DATABASE_URL"] = (
    "postgresql://perfumes_eye:localdev123@localhost:5432/perfumes_eye_test_empty"
)
os.environ["APP_ENV"] = "test"
os.environ["ALEMBIC_FORCE_OFFLINE"] = "1"
os.environ["RATE_LIMIT_ENABLED"] = "false"

import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Run the payment tests
exit_code = pytest.main(["tests/test_payments.py", "-v", "--tb=short"])
sys.exit(exit_code)
