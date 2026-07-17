param(
  [int]$FrontendPort = 3001,
  [switch]$SkipBootstrap
)

$projectRoot = Resolve-Path (Join-Path $PSScriptRoot "..\..")

$activateCandidates = @(
  (Join-Path $projectRoot "venv\Scripts\Activate.ps1"),
  (Join-Path $projectRoot ".venv\Scripts\Activate.ps1")
)
$activatePath = $activateCandidates | Where-Object { Test-Path $_ } | Select-Object -First 1

if (-not $activatePath) {
  Write-Error "No virtualenv activate script found. Expected one of: venv\\Scripts\\Activate.ps1 or .venv\\Scripts\\Activate.ps1"
  exit 1
}

$frontendDir = Join-Path $projectRoot "helpdesk\frontend"
if (-not (Test-Path (Join-Path $frontendDir "package.json"))) {
  Write-Error "Frontend package.json not found at $frontendDir"
  exit 1
}

$apiBase = "http://127.0.0.1:8000/api/v1"
$lanIps = @()
try {
  $lanIps = Get-NetIPAddress -AddressFamily IPv4 -ErrorAction Stop |
    Where-Object { $_.IPAddress -notlike "127.*" -and $_.IPAddress -notlike "169.254*" } |
    Select-Object -ExpandProperty IPAddress -Unique
} catch {
  $lanIps = @()
}

$allowedHostsParts = @("127.0.0.1", "localhost", "host.docker.internal", "0.0.0.0") + $lanIps
$allowedHosts = ($allowedHostsParts | Where-Object { $_ } | Select-Object -Unique) -join ","

$corsParts = @(
  "http://127.0.0.1:$FrontendPort",
  "http://localhost:$FrontendPort",
  "http://host.docker.internal:$FrontendPort",
  "http://127.0.0.1:8000",
  "http://localhost:8000",
  "http://host.docker.internal:8000"
)
foreach ($ip in $lanIps) {
  $corsParts += "http://${ip}:$FrontendPort"
}
$corsOrigins = ($corsParts | Select-Object -Unique) -join ","
$psExe = "$env:WINDIR\System32\WindowsPowerShell\v1.0\powershell.exe"

function Start-DevTerminal {
  param(
    [string]$Title,
    [string]$CommandBlock
  )

  $script = @"
`$Host.UI.RawUI.WindowTitle = '$Title'
Set-Location '$projectRoot'
$CommandBlock
"@
  Start-Process -FilePath $psExe -ArgumentList "-NoExit", "-ExecutionPolicy", "Bypass", "-Command", $script | Out-Null
}

if (-not $SkipBootstrap) {
  $infraCommand = @"
powershell -ExecutionPolicy Bypass -File scripts\saas\bootstrap-local.ps1
"@
  Start-DevTerminal -Title "Infra (Docker Compose)" -CommandBlock $infraCommand
}

$waitForInfraScript = @"
function Wait-ForTcpPort {
  param(
    [string]`$TargetHost,
    [int]`$Port,
    [int]`$TimeoutSec = 180
  )

  Write-Host "Waiting for `${TargetHost}:`$Port ..."
  `$deadline = (Get-Date).AddSeconds(`$TimeoutSec)
  while ((Get-Date) -lt `$deadline) {
    `$client = New-Object System.Net.Sockets.TcpClient
    try {
      `$async = `$client.BeginConnect(`$TargetHost, `$Port, `$null, `$null)
      if (`$async.AsyncWaitHandle.WaitOne(1000, `$false) -and `$client.Connected) {
        `$client.EndConnect(`$async)
        `$client.Close()
        Write-Host "Ready: `${TargetHost}:`$Port"
        return
      }
    } catch {
      # Continue waiting
    } finally {
      `$client.Close()
    }
    Start-Sleep -Seconds 1
  }

  throw "Timeout while waiting for `${TargetHost}:`$Port after `$TimeoutSec seconds."
}

Wait-ForTcpPort -TargetHost "127.0.0.1" -Port 5432 -TimeoutSec 180
Wait-ForTcpPort -TargetHost "127.0.0.1" -Port 6379 -TimeoutSec 180
"@

$backendCommand = @"
& '$activatePath'
`$env:DATABASE_URL = 'postgresql://helpdesk:helpdesk@127.0.0.1:5432/helpdesk'
`$env:REDIS_URL = 'redis://127.0.0.1:6379/0'
`$env:ALLOWED_HOSTS = '$allowedHosts'
`$env:DEBUG_ALLOW_ALL_HOSTS = '1'
`$env:FRONTEND_BASE_URL = 'http://127.0.0.1:$FrontendPort'
`$env:CORS_ALLOWED_ORIGINS = '$corsOrigins'
$waitForInfraScript
python manage.py migrate
python manage.py bootstrap_tenant_defaults
python manage.py seed_rbac_defaults
python manage.py runserver 127.0.0.1:8000
"@
Start-DevTerminal -Title "Backend (Django)" -CommandBlock $backendCommand

$frontendCommand = @"
Set-Location '$frontendDir'
`$env:NEXT_PUBLIC_API_BASE_URL = '$apiBase'
if (Test-Path .next) { Remove-Item -Recurse -Force .next }
npm.cmd ci
if (`$LASTEXITCODE -ne 0) {
  Write-Warning "npm ci failed, retrying with npm install --ignore-scripts"
  npm.cmd install --ignore-scripts
}
npm.cmd run dev -- -p $FrontendPort
"@
Start-DevTerminal -Title "Frontend (Next.js)" -CommandBlock $frontendCommand

$workerCommand = @"
& '$activatePath'
`$env:DATABASE_URL = 'postgresql://helpdesk:helpdesk@127.0.0.1:5432/helpdesk'
`$env:REDIS_URL = 'redis://127.0.0.1:6379/0'
$waitForInfraScript
python -m celery -A config worker -l info
"@
Start-DevTerminal -Title "Worker (Celery)" -CommandBlock $workerCommand

Write-Host "Opened development terminals:"
if (-not $SkipBootstrap) {
  Write-Host "1. Infra (Docker Compose)"
}
Write-Host "2. Backend (Django @ 8000)"
Write-Host "3. Frontend (Next.js @ $FrontendPort)"
Write-Host "4. Worker (Celery)"
Write-Host ""
Write-Host "URLs:"
Write-Host "- Frontend:   http://127.0.0.1:$FrontendPort/login"
Write-Host "- Backend:    http://127.0.0.1:8000/"
Write-Host "- API Health: http://127.0.0.1:8000/api/v1/health/"
Write-Host "- Grafana:    http://127.0.0.1:3000/"
Write-Host "- Prometheus: http://127.0.0.1:9090/"
