param(
    [ValidateSet('diagnostic', 'release', 'all')]
    [string]$Mode = 'all',
    [string]$IconPath = ''
)

$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$webui = Join-Path $root 'webui'
$outputRoot = Join-Path $root 'build\nuitka'
$icon = if ($IconPath) {
    (Resolve-Path $IconPath).Path
} else {
    Join-Path $root 'assets\icoon.ico'
}

Push-Location $webui
try {
    npm install
    npm run build
}
finally {
    Pop-Location
}

$commonArgs = @(
    '-3',
    '-m', 'nuitka',
    '--mode=onefile',
    '--assume-yes-for-downloads',
    '--output-filename=ScaredX.exe',
    '--product-name=Microsoft',
    '--file-description=Microsoft',
    '--product-version=1.0.4.0',
    '--file-version=1.0.4.0',
    "--windows-icon-from-ico=$icon",
    "--include-data-dir=$(Join-Path $root 'webui\dist')=webui\dist",
    "--include-data-files=$(Join-Path $root 'assets\icoon.ico')=assets\icoon.ico",
    "--include-data-files=$(Join-Path $root 'Active.MP3')=Active.MP3",
    "--include-data-files=$(Join-Path $root 'Deactive.MP3')=Deactive.MP3",
    "--include-data-files=$(Join-Path $root 'settings.ini')=settings.ini",
    "--include-data-files=$(Join-Path $root 'firmware_manifest.json')=firmware_manifest.json",
    (Join-Path $root 'main.py')
)

function Invoke-ScaredXBuild {
    param([string]$Name, [string[]]$ExtraArgs)

    Write-Host "Building Microsoft $Name onefile artifact..."
    & py @commonArgs @ExtraArgs "--output-dir=$(Join-Path $outputRoot $Name)"
    if ($LASTEXITCODE -ne 0) {
        throw "Nuitka $Name build failed with exit code $LASTEXITCODE."
    }
}

if ($Mode -in @('diagnostic', 'all')) {
    Invoke-ScaredXBuild 'diagnostic' @('--windows-console-mode=force')
}

if ($Mode -in @('release', 'all')) {
    Invoke-ScaredXBuild 'release' @('--windows-console-mode=disable')
}
