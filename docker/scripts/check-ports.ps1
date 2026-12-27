$ErrorActionPreference = 'Stop'
$ports = @{ FORMA_FRONTEND_PORT = '5175'; FORMA_MAILPIT_PORT = '8026' }
$path = Join-Path $PSScriptRoot '../../.env'
if (Test-Path $path) {
    foreach ($line in [IO.File]::ReadLines((Resolve-Path $path))) {
        if ($line -match '^(FORMA_FRONTEND_PORT|FORMA_MAILPIT_PORT)=(.*)$') { $ports[$Matches[1]] = $Matches[2] }
    }
}
foreach ($key in @($ports.Keys)) {
    $override = [Environment]::GetEnvironmentVariable($key)
    if ($override) { $ports[$key] = $override }
    $port = [int]$ports[$key]
    if ($port -lt 1 -or $port -gt 65535) { throw "Invalid port for $key" }
    $listener = [Net.Sockets.TcpListener]::new([Net.IPAddress]::Loopback, $port)
    try {
        $listener.ExclusiveAddressUse = $true
        $listener.Start()
        Write-Output "$key available on 127.0.0.1:$port"
    } finally { $listener.Stop() }
}
if ([int]$ports.FORMA_FRONTEND_PORT -eq [int]$ports.FORMA_MAILPIT_PORT) { throw 'Duplicate ports' }
