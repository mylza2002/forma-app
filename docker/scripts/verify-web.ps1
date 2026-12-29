$ErrorActionPreference = 'Stop'
if ((Get-Location).Path -ne (Resolve-Path "$PSScriptRoot/../..").Path) { throw 'Run from project root' }
if ($env:FORMA_WEB_URL) { throw 'Unset FORMA_WEB_URL for local verification' }
if ($env:COMPOSE_PROJECT_NAME -and $env:COMPOSE_PROJECT_NAME -ne 'forma') { throw 'Development only' }
$npm = if ($env:OS -eq 'Windows_NT') { 'npm.cmd' } else { 'npm' }
$binding = docker compose -p forma port frontend 5173
if ($LASTEXITCODE -or $binding -notmatch '^127\.0\.0\.1:\d+$') { throw 'Vite loopback binding' }
$services = docker compose -p forma ps --format json | ForEach-Object { $_ | ConvertFrom-Json }
if ($LASTEXITCODE -or $services.Count -ne 7 -or ($services | Where-Object Health -ne 'healthy')) { throw 'Expected 7 healthy services' }
$services | Select-Object Service, Health
$env:FORMA_DEV_URL = "http://$binding"
try {
    & $npm --prefix frontend run e2e
    if ($LASTEXITCODE) { throw 'Vite E2E' }
    $id = docker run --rm -d --network forma_app -p 127.0.0.1::8080 forma-proxy:foundation
    if ($LASTEXITCODE -or !$id) { throw 'Nginx' }
    try {
        $address = docker port $id 8080/tcp
        if ($LASTEXITCODE -or $address -notmatch '^127\.0\.0\.1:\d+$') { throw 'Unexpected binding' }
        $env:FORMA_WEB_URL = "http://$address"
        & $npm --prefix frontend run e2e
        if ($LASTEXITCODE) { throw 'Nginx E2E' }
    } finally {
        Remove-Item Env:\FORMA_WEB_URL -ErrorAction SilentlyContinue
        docker stop $id
    }
} finally {
    Remove-Item Env:\FORMA_DEV_URL -ErrorAction SilentlyContinue
}
