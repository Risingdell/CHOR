# Installs this complete source release into the current Windows user's profile.
# Run from an extracted release archive. It is intentionally visible and prompts
# for the local API key rather than shipping credentials with the release.
[CmdletBinding()]
param(
    [string]$InstallDir = (Join-Path $env:LOCALAPPDATA "TestPageOCRHelper"),
    [switch]$UsePackagedEnv,
    [switch]$NoLaunch
)

$ErrorActionPreference = "Stop"
$sourceRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$requiredFiles = @("app.py", "core.py", "requirements.txt", ".env.example")
foreach ($file in $requiredFiles) {
    if (-not (Test-Path (Join-Path $sourceRoot $file))) {
        throw "This installer must be run from a complete Test Page OCR Helper release. Missing: $file"
    }
}

function Get-PythonLauncher {
    $py = Get-Command py.exe -ErrorAction SilentlyContinue
    if ($py) { return @{ Executable = $py.Source; Arguments = @("-3") } }
    $python = Get-Command python.exe -ErrorAction SilentlyContinue
    if ($python) { return @{ Executable = $python.Source; Arguments = @() } }
    return $null
}

Write-Host "Installing Test Page OCR Helper to $InstallDir" -ForegroundColor Cyan
$pythonArgs = Get-PythonLauncher
if (-not $pythonArgs) {
    $winget = Get-Command winget.exe -ErrorAction SilentlyContinue
    if (-not $winget) {
        throw "Python is not installed and Windows Package Manager (winget) is unavailable. Install Python 3.11+ and run this installer again."
    }
    Write-Host "Installing Python 3.12 for the current device..."
    & $winget.Source install --id Python.Python.3.12 --exact --silent --accept-package-agreements --accept-source-agreements
    $pythonArgs = Get-PythonLauncher
    if (-not $pythonArgs) {
        throw "Python was installed, but this PowerShell session cannot find it yet. Open a new PowerShell window and rerun install.ps1."
    }
}

New-Item -ItemType Directory -Path $InstallDir -Force | Out-Null
$copyExcludes = @(".venv", "__pycache__", ".git", "dist", "build", "clipboard_test.log")
if (-not $UsePackagedEnv -or (Test-Path (Join-Path $InstallDir ".env"))) {
    # Keep the destination device's existing configuration on updates, including
    # its device-specific capture rectangle and any locally rotated API keys.
    $copyExcludes += ".env"
}
Get-ChildItem -LiteralPath $sourceRoot -Force | Where-Object { $copyExcludes -notcontains $_.Name } |
    Copy-Item -Destination $InstallDir -Recurse -Force

$venvPython = Join-Path $InstallDir ".venv\Scripts\python.exe"
if (-not (Test-Path $venvPython)) {
    Write-Host "Creating Python environment..."
    & $pythonArgs.Executable @($pythonArgs.Arguments) -m venv (Join-Path $InstallDir ".venv")
}
Write-Host "Installing project dependencies..."
& $venvPython -m pip install --disable-pip-version-check -r (Join-Path $InstallDir "requirements.txt")

$tesseract = Get-Command tesseract.exe -ErrorAction SilentlyContinue
if (-not $tesseract) {
    $winget = Get-Command winget.exe -ErrorAction SilentlyContinue
    if ($winget) {
        Write-Host "Installing Tesseract OCR..."
        & $winget.Source install --id UB-Mannheim.TesseractOCR --exact --silent --accept-package-agreements --accept-source-agreements
    } else {
        Write-Warning "Tesseract was not found. Clipboard mode will work; screen OCR needs Tesseract."
    }
}

# A package-manager install can update PATH only for new terminal sessions.
# Persist the common installed path in this application's local configuration.
$tesseractCandidates = @(
    (Join-Path $env:ProgramFiles "Tesseract-OCR\tesseract.exe"),
    (Join-Path ${env:ProgramFiles(x86)} "Tesseract-OCR\tesseract.exe")
) | Where-Object { Test-Path $_ }

$envPath = Join-Path $InstallDir ".env"
if (-not (Test-Path $envPath)) {
    Copy-Item (Join-Path $InstallDir ".env.example") $envPath
    $key = Read-Host "Enter this device's Groq API key (or press Enter to configure later)"
    if ($key) {
        (Get-Content $envPath) -replace '^GROQ_API_KEY=$', "GROQ_API_KEY=$key" | Set-Content -Encoding utf8 $envPath
    }
}
if ($tesseractCandidates) {
    $tesseractSetting = "TESSERACT_CMD=$($tesseractCandidates[0])"
    $envLines = Get-Content $envPath
    if ($envLines | Select-String -Quiet '^TESSERACT_CMD=') {
        $envLines -replace '^TESSERACT_CMD=.*$', $tesseractSetting | Set-Content -Encoding utf8 $envPath
    } else {
        Add-Content -Encoding utf8 -Path $envPath -Value $tesseractSetting
    }
}

Write-Host "Installation complete. Full source code is available at: $InstallDir" -ForegroundColor Green
Write-Host "The region selector will now open. Select only the browser area of your authorized test page."
if (-not $NoLaunch) {
    Push-Location $InstallDir
    try {
        & $venvPython app.py --select-region
        if ((Get-Content $envPath | Select-String -Quiet '^GROQ_API_KEY=.+')) {
            & $venvPython app.py --check-setup
            Write-Host "Starting Test Page OCR Helper..." -ForegroundColor Green
            & $venvPython app.py
        } else {
            Write-Host "Add GROQ_API_KEY to $envPath, then launch with: $venvPython app.py"
        }
    } finally {
        Pop-Location
    }
}
