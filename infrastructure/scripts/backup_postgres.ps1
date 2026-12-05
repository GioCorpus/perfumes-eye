<#>
.SYNOPSIS
    Perfumes EYE - PostgreSQL Backup Script (PowerShell)
    Creates timestamped backups with retention policy

.DESCRIPTION
    Uses pg_dump via docker exec to create compressed SQL backups
    of the Perfumes EYE database. Supports configurable retention.

.PARAMETER ContainerName
    Docker container name for PostgreSQL (default: perfumes-eye-db)

.PARAMETER DatabaseName
    Database name (default: perfumes_eye)

.PARAMETER DatabaseUser
    Database user (default: perfumes_eye)

.PARAMETER BackupDir
    Backup directory (default: /backups)

.PARAMETER RetentionDays
    Days to retain backups (default: 30)

.EXAMPLE
    .\backup_postgres.ps1

.EXAMPLE
    .\backup_postgres.ps1 -RetentionDays 60 -BackupDir "C:\backups"
#>

param(
    [string]$ContainerName = "perfumes-eye-db",
    [string]$DatabaseName = "perfumes_eye",
    [string]$DatabaseUser = "perfumes_eye",
    [string]$BackupDir = "/backups",
    [int]$RetentionDays = 30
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

$Timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
$BackupFile = Join-Path $BackupDir "perfumes_eye_${DatabaseName}_${Timestamp}.sql.gz"

# Ensure backup directory exists
if (-not (Test-Path $BackupDir)) {
    New-Item -Path $BackupDir -ItemType Directory -Force | Out-Null
}

Write-Host "[$(Get-Date)] Starting backup of $DatabaseName..."

try {
    # Create backup using pg_dump from inside the container
    $cmd = "pg_dump -U $DatabaseUser -d $DatabaseName --no-owner --no-privileges --no-tablespaces --clean --if-exists --create | gzip"
    docker exec -e PGPASSWORD=$PostgresPassword $ContainerName sh -c $cmd | Set-Content -Path $BackupFile -Encoding Byte

    if (-not (Test-Path $BackupFile) -or (Get-Item $BackupFile).Length -eq 0) {
        Write-Error "Backup file is empty or was not created"
        if (Test-Path $BackupFile) { Remove-Item $BackupFile -Force }
        exit 1
    }

    $BackupSize = (Get-Item $BackupFile).Length
    $BackupSizeMB = [math]::Round($BackupSize / 1MB, 2)
    Write-Host "[$(Get-Date)] Backup completed: $BackupFile ($BackupSizeMB MB)"

    # Cleanup old backups
    Write-Host "[$(Get-Date)] Cleaning up backups older than $RetentionDays days..."
    $cutoff = (Get-Date).AddDays(-$RetentionDays)
    Get-ChildItem -Path $BackupDir -Filter "perfumes_eye_${DatabaseName}_*.sql.gz" -File |
        Where-Object { $_.LastWriteTime -lt $cutoff } |
        ForEach-Object {
            Write-Host "  Deleting: $($_.Name)"
            Remove-Item $_.FullName -Force
        }

    # List remaining backups
    Write-Host "[$(Get-Date)] Remaining backups:"
    Get-ChildItem -Path $BackupDir -Filter "perfumes_eye_${DatabaseName}_*.sql.gz" -File |
        Sort-Object LastWriteTime -Descending |
        ForEach-Object {
            $sizeMB = [math]::Round($_.Length / 1MB, 2)
            Write-Host "  $($_.Name) - $sizeMB MB - $($_.LastWriteTime)"
        }

    Write-Host "[$(Get-Date)] Backup process completed successfully"
}
catch {
    Write-Error "[$(Get-Date)] ERROR: Backup failed - $($_.Exception.Message)"
    if (Test-Path $BackupFile) { Remove-Item $BackupFile -Force -ErrorAction SilentlyContinue }
    exit 1
}