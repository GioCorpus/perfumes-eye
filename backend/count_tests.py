import subprocess
out = subprocess.check_output(['git', 'show', '5b87e4fb:backend/tests/test_catalog.py'], text=True)
print(out.count('def test_'))cd backend
ruff check --fix .
ruff check .
pytest -