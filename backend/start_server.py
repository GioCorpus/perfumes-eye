import os
import subprocess

os.chdir(r"C:\Users\HP\Documents\Documentos Personales GACB\Demo\perfumes-eye\backend")
subprocess.run(
    [
        r".venv\Scripts\python.exe",
        "-m",
        "uvicorn",
        "app.main:app",
        "--host",
        "127.0.0.1",
        "--port",
        "8000",
    ]
)
