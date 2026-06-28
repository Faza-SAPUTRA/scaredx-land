param(
    [string]$Fqbn = 'arduino:avr:leonardo',
    [string]$Sketch = '1Arduino',
    [string]$Version = 'dev'
)

$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$tools = Join-Path $root 'tools'
$cli = Join-Path $tools 'arduino-cli.exe'
$sketchPath = Join-Path $root $Sketch
$output = Join-Path $root 'build\firmware'

if (-not (Test-Path $cli)) {
    py (Join-Path $tools 'upload_sketch.py') --install-cli | Out-Host
}

if (-not (Test-Path $cli)) {
    throw 'arduino-cli.exe was not found. Run tools\upload_sketch.py --install-cli first.'
}

New-Item -ItemType Directory -Force -Path $output | Out-Null

$coreListJson = & $cli core list --format json
if ($LASTEXITCODE -ne 0) { throw 'arduino-cli core list failed.' }
$coreList = $coreListJson | ConvertFrom-Json
$coreInstalled = ($coreList.platforms | Where-Object { $_.id -eq 'arduino:avr' -or $_.ID -eq 'arduino:avr' })
if (-not $coreInstalled) {
    & $cli core update-index
    if ($LASTEXITCODE -ne 0) { throw 'arduino-cli core update-index failed.' }

    & $cli core install arduino:avr
    if ($LASTEXITCODE -ne 0) { throw 'arduino-cli core install arduino:avr failed.' }
}
else {
    Write-Host 'Arduino AVR core already installed; skipping core install to preserve local core files.'
}

& $cli compile --fqbn $Fqbn --export-binaries --output-dir $output $sketchPath
if ($LASTEXITCODE -ne 0) { throw 'arduino-cli compile failed.' }

$hex = Get-ChildItem -Path $output -Filter '*.hex' -File |
    Where-Object { $_.Name -notmatch 'with_bootloader' } |
    Sort-Object LastWriteTime -Descending |
    Select-Object -First 1
if (-not $hex) { throw 'No .hex firmware was produced.' }

$hash = (Get-FileHash -Algorithm SHA256 -LiteralPath $hex.FullName).Hash.ToLowerInvariant()
$manifest = [ordered]@{
    filename = $hex.Name
    version = $Version
    fqbn = $Fqbn
    sha256 = $hash
    built_at = (Get-Date).ToUniversalTime().ToString('o')
}

$manifestPath = Join-Path $output 'firmware-release.json'
$manifest | ConvertTo-Json | Set-Content -Encoding UTF8 -Path $manifestPath

Write-Host "Firmware: $($hex.FullName)"
Write-Host "SHA-256 : $hash"
Write-Host "Manifest: $manifestPath"
