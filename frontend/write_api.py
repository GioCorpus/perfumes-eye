import subprocess
result = subprocess.run([
    "powershell", "-Command",
    "Get-Content -Path 'api_client_content.txt' -Raw | Set-Content -Path 'src\\\\services\\\\api.ts' -Encoding UTF8"
], cwd=r"c:\Users\HP\Documents\Documentos Personales GACB\Demo\perfumes-eye\frontend", capture_output=True, text=True)
print(result.stdout)
print(result.stderr)
print(result.returncode)