$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot

$pythonArgs = @()
$pythonCommand = $null

if (Get-Command py -ErrorAction SilentlyContinue) {
    & py -3 -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 11) else 1)' 2>$null
    if ($LASTEXITCODE -eq 0) {
        $pythonCommand = 'py'
        $pythonArgs = @('-3')
    }
}

if (-not $pythonCommand -and (Get-Command python -ErrorAction SilentlyContinue)) {
    & python -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 11) else 1)' 2>$null
    if ($LASTEXITCODE -eq 0) {
        $pythonCommand = 'python'
    }
}

if (-not $pythonCommand) {
    Write-Host 'Python 3.11 or newer is required.' -ForegroundColor Red
    Write-Host 'Install Python from https://www.python.org/downloads/windows/'
    exit 1
}

& $pythonCommand @pythonArgs installer.py
exit $LASTEXITCODE
