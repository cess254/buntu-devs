Write-Host "Starting SaaS local infrastructure..."
docker info *> $null
if ($LASTEXITCODE -ne 0) {
  Write-Error "Docker engine is not running. Start Docker Desktop and retry."
  exit 1
}

docker compose -f infrastructure/docker-compose.saas.local.yml up -d

Write-Host ""
Write-Host "Services:"
Write-Host "Postgres:   localhost:5432"
Write-Host "Redis:      localhost:6379"
Write-Host "MinIO API:  localhost:9000"
Write-Host "MinIO UI:   localhost:9001"
Write-Host "Prometheus: localhost:9090"
Write-Host "Grafana:    localhost:3000"
