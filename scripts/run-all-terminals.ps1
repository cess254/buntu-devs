param(
  [int]$FrontendPort = 3001,
  [switch]$SkipBootstrap
)

$ErrorActionPreference = "Stop"

$projectRoot = Resolve-Path (Join-Path $PSScriptRoot "..")
$launcherScript = Join-Path $projectRoot "scripts\saas\open-dev-terminals.ps1"

if (-not (Test-Path $launcherScript)) {
  Write-Error "Launcher script not found: $launcherScript"
  exit 1
}

Set-Location $projectRoot

$args = @("-ExecutionPolicy", "Bypass", "-File", $launcherScript, "-FrontendPort", $FrontendPort)
if ($SkipBootstrap) {
  $args += "-SkipBootstrap"
}

Write-Host "Starting all development terminals..."
Write-Host "Frontend port: $FrontendPort"
if ($SkipBootstrap) {
  Write-Host "Infra bootstrap: skipped"
} else {
  Write-Host "Infra bootstrap: enabled"
}

powershell @args
