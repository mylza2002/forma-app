$ErrorActionPreference = 'Stop'
$root = Resolve-Path "$PSScriptRoot/../.."
$path = Join-Path $root '.env'
if (Test-Path -LiteralPath $path) { throw '.env already exists. Keep existing credentials.' }
$bytes = New-Object byte[] 32
$rng = [Security.Cryptography.RandomNumberGenerator]::Create()
try { $rng.GetBytes($bytes) } finally { $rng.Dispose() }
$template = [IO.File]::ReadAllText((Join-Path $root '.env.example'))
$content = $template -replace '(?m)^FORMA_DB_PASSWORD=(?=\r?$)', ('FORMA_DB_PASSWORD=' + [Convert]::ToBase64String($bytes))
if ($content -eq $template) { throw 'Template mismatch' }
$stream = [IO.File]::Open($path, 'CreateNew', 'Write', 'None')
try {
    $data = [Text.Encoding]::UTF8.GetBytes($content)
    $stream.Write($data, 0, $data.Length)
} finally { $stream.Dispose() }
