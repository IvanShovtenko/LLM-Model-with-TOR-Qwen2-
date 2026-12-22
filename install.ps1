$ErrorActionPreference = 'Stop'
$Repository = 'IvanShovtenko/LLM-Model-with-TOR-Qwen2-'
$InstallRoot = $env:TOR_MCP_INSTALL_DIR
if ([string]::IsNullOrWhiteSpace($InstallRoot)) {
    $InstallRoot = Join-Path $env:LOCALAPPDATA 'Programs\Tor-Browser-MCP'
}

# Running this file from a source checkout installs that checkout. When the
# same script is piped from GitHub with irm | iex, PSScriptRoot is empty and
# this bootstrap downloads the current release (or main before first release).
$SourceRoot = $null
if (-not [string]::IsNullOrWhiteSpace($PSCommandPath)) {
    $scriptDirectory = Split-Path -Parent $PSCommandPath
    $candidate = Join-Path $scriptDirectory 'installer.py'
    if (Test-Path -LiteralPath $candidate) {
        $SourceRoot = $scriptDirectory
        $InstallRoot = $SourceRoot
    }
}

if (-not $SourceRoot) {
    Write-Host 'Tor-Browser-MCP bootstrap installer' -ForegroundColor Cyan
    Write-Host "Installing into: $InstallRoot"
    $tempRoot = Join-Path ([System.IO.Path]::GetTempPath()) ([Guid]::NewGuid().ToString('N'))
    $archive = Join-Path $tempRoot 'source.zip'
    $extractRoot = Join-Path $tempRoot 'source'
    New-Item -ItemType Directory -Force -Path $tempRoot, $extractRoot, $InstallRoot | Out-Null
    try {
        $archiveUrl = $null
        try {
            $release = Invoke-RestMethod -Uri "https://api.github.com/repos/$Repository/releases/latest" -Headers @{ 'User-Agent' = 'Tor-Browser-MCP-installer' }
            $archiveUrl = $release.zipball_url
        } catch {
            $archiveUrl = "https://api.github.com/repos/$Repository/zipball/main"
        }
        if ([string]::IsNullOrWhiteSpace($archiveUrl)) {
            $archiveUrl = "https://api.github.com/repos/$Repository/zipball/main"
        }
        Write-Host 'Downloading project source from GitHub...'
        Invoke-WebRequest -UseBasicParsing -Uri $archiveUrl -OutFile $archive
        Expand-Archive -LiteralPath $archive -DestinationPath $extractRoot -Force
        $sourceFolder = Get-ChildItem -LiteralPath $extractRoot -Directory | Select-Object -First 1
        if (-not $sourceFolder) { throw 'The downloaded GitHub archive is empty.' }
        Get-ChildItem -LiteralPath $sourceFolder.FullName -Force | ForEach-Object {
            Copy-Item -LiteralPath $_.FullName -Destination $InstallRoot -Recurse -Force
        }
        $SourceRoot = $InstallRoot
    } finally {
        Remove-Item -LiteralPath $tempRoot -Recurse -Force -ErrorAction SilentlyContinue
    }
}

# uv bootstraps a managed Python 3.12 runtime, so the user does not need to
# pre-install Python or edit the system Python installation.
$uvCommand = Get-Command uv -ErrorAction SilentlyContinue
$uvPath = if ($uvCommand) { $uvCommand.Source } else { $null }
if (-not $uvPath) {
    Write-Host 'Installing uv (Python environment manager)...'
    $uvInstaller = Invoke-RestMethod -Uri 'https://astral.sh/uv/install.ps1'
    Invoke-Expression $uvInstaller
    $candidates = @(
        (Join-Path $env:USERPROFILE '.local\bin\uv.exe'),
        (Join-Path $env:USERPROFILE '.cargo\bin\uv.exe')
    )
    foreach ($path in $candidates) {
        if (Test-Path -LiteralPath $path) { $uvPath = $path; break }
    }
}
if (-not $uvPath) {
    $uvCommand = Get-Command uv -ErrorAction SilentlyContinue
    if ($uvCommand) { $uvPath = $uvCommand.Source }
}
if (-not $uvPath) { throw 'uv installation could not be located. Install it from https://docs.astral.sh/uv/ and rerun install.ps1.' }

Write-Host 'Installing managed Python 3.12...'
& $uvPath python install 3.12
if ($LASTEXITCODE -ne 0) { throw 'uv could not install Python 3.12.' }

Write-Host 'Starting Tor-Browser-MCP setup...'
Push-Location $SourceRoot
try {
    & $uvPath run --python 3.12 --no-project (Join-Path $SourceRoot 'installer.py')
    if ($LASTEXITCODE -ne 0) { throw "Tor-Browser-MCP setup failed with exit code $LASTEXITCODE." }
} finally {
    Pop-Location
}
