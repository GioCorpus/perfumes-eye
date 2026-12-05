<#>
.SYNOPSIS
    Perfumes EYE - PostgreSQL Restore Script (PowerShell)
    Restores database from a backup file

.DESCRIPTION
    Uses pg_restore/psql via docker exec to restore the Perfumes EYE database
    from a compressed SQL backup file.

.PARAMETER BackupFile
    Path to backup file (relative to BACKUP_DIR or absolute)

.PARAMETER ContainerName
    Docker container name for PostgreSQL (default: perfumes-eye-db)

.PARAMETER DatabaseName
    Database name (default: perfumes_eye)

.PARAMETER DatabaseUser
    Database user (default: perfumes_eye)

.PARAMETER BackupDir
    Backup directory (default: /backups)

.EXAMPLE
    .\restore_postgres.ps1 "perfumes_eye_perfumes_eye_20241201_030000.sql.gz"

.EXAMPLE
    .\restore_postgres.ps1 "C:\backups\perfumes_eye_perfumes_eye_20241201_030000.sql.gz"
#>

param(
    [Parameter(Mandatory=$true, Position=0)]
    [string]$BackupFile,

    [string]$ContainerName = "perfumes-eye-db",
    [string]$DatabaseName = "perfumes_eye",
    [string]$DatabaseUser = "perfumes_eye",
    [string]$BackupDir = "/backups"
)

$ErrorActionPreference = "Stop"

# Load environment variables if .env exists
if (Test-Path ".env") {
    $envContent = Get-Content ".env" -Raw
    $envContent -split "`n" | ForEach-Object {
        if ($_ -match '^([^#=]+)=(.*)$') {
            $key = $matches[1].Trim()
            $value = $matches[2].Trim()
            if ($value -match '^"(.*)"$') { $value = $matches[1] }
            [Environment]::SetEnvironmentVariable($key, $value, "Process")
        }
    }
}

$PostgresPassword = $env:POSTGRES_PASSWORD
if (-not $PostgresPassword) {
    Write-Error "POSTGRES_PASSWORD environment variable not set"
    exit 1
}

# Resolve backup file path
if (-not [IO.Path]::IsPathRooted($BackupFile)) {
    $BackupFile = Join-Path $BackupDir $BackupFile
}

if (-not (Test-Path $BackupFile)) {
    Write-Error "Backup file not found: $BackupFile"
    Write-Host "Available backups:"
    Get-ChildItem -Path $BackupDir -Filter "perfumes_eye_${DatabaseName}_*.sql.gz" -File |
        Sort-Object LastWriteTime -Descending |
        ForEach-Object {
            $sizeMB = [math]::Round($_.Length / 1MB, 2)
            Write-Host "  $($_.Name) - $sizeMB MB - $($_.LastWriteTime)"
        }
    exit 1
}

Write-Host "[$(Get-Date)] Starting restore of $DatabaseName from $BackupFile..."
Write-Warning "This will DESTROY all current data in $DatabaseName!"

$confirm = Read-Host "Are you sure you want to continue? (yes/no)"
if ($confirm -notmatch '^[Yy][Ee][Ss]$') {
    Write-Host "Aborted."
    exit 1
}

# Stop application containers
Write-Host "[$(Get-Date)] Stopping application services..."
docker compose -f docker-compose.prod.yml stop backend frontend caddy 2>$null

# Drop and recreate database
Write-Host "[$(Get-Date)] Dropping and recreating database..."
$dropCreateCmd = "DROP DATABASE IF EXISTS `"$DatabaseName`"; CREATE DATABASE `"$DatabaseName`" OWNER `"$DatabaseUser`";"
docker exec -e PGPASSWORD=$PostgresPassword $ContainerName psql -U $DatabaseUser -d postgres -c $dropCreateCmd

# Restore from backup
Write-Host "[$(Get-Date)] Restoring from backup..."
try {
    if ($BackupFile -like "*.gz") {
        $cmd = "gunzip -c `"$BackupFile`" | psql -U $DatabaseUser -d $DatabaseName"
        docker exec -i -e PGPASSWORD=$PostgresPassword $ContainerName sh -c $cmd
    }
    else {
        docker exec -i -e PGPASSWORD=$PostgresPassword $ContainerName psql -U $DatabaseUser -d $DatabaseName < $BackupFile
    }
}
catch {
    Write-Error "[$(Get-Date)] ERROR: Restore failed - $($_.Exception.Message)"
    exit 1
}

Write-Host "[$(Get-Date)] Restore completed successfully"
Write-Host "[$(Get-Date)] Restarting application services..."
docker compose -f docker-compose.prod.yml start backend frontend caddy

Write-Host "[$(Get-Date)] Waiting for services to be healthy..."
Start-Sleep -Seconds 10

# Verify restore
try {
    $health = docker compose -f docker-compose.prod.yml exec -T backend curl -f -s http://localhost:8000/health/ready
    if ($LASTEXITCODE -eq 0) {
        Write-Host "[$(Get-Date)] Health check passed - restore verified"
    }
    else {
        Write-Warning "[$(Get-Date)] Health check failed - please verify manually"
    }
}
catch {
    Write-Warning "[$(Get-Date)] Could not verify health - please check manually"
}

Write-Host "[$(Get-Date)] Restore process completed"