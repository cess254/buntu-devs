$projectRoot = Resolve-Path (Join-Path $PSScriptRoot "..")
$activatePath = Join-Path $projectRoot ".venv\\Scripts\\Activate.ps1"

if (-not (Test-Path $activatePath)) {
  Write-Error "Virtualenv not found at $activatePath. Create it with: py -3.12 -m venv .venv"
  exit 1
}

& $activatePath
Set-Location $projectRoot

if (-not $env:DATABASE_URL) {
  $env:DATABASE_URL = "postgresql://helpdesk:helpdesk@127.0.0.1:5432/helpdesk"
}
if (-not $env:REDIS_URL) {
  $env:REDIS_URL = "redis://127.0.0.1:6379/0"
}
if (-not $env:ALLOWED_HOSTS) {
  $env:ALLOWED_HOSTS = "127.0.0.1,localhost,host.docker.internal,0.0.0.0"
}
if (-not $env:DEBUG_ALLOW_ALL_HOSTS) {
  $env:DEBUG_ALLOW_ALL_HOSTS = "1"
}
if (-not $env:FRONTEND_BASE_URL) {
  $env:FRONTEND_BASE_URL = "http://127.0.0.1:3001"
}
if (-not $env:CORS_ALLOWED_ORIGINS) {
  $env:CORS_ALLOWED_ORIGINS = "http://127.0.0.1:3001,http://localhost:3001,http://host.docker.internal:3001,http://127.0.0.1:8000,http://localhost:8000,http://host.docker.internal:8000"
}

python manage.py runserver
