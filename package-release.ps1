# Creates a portable source archive for release/distribution.
# The archive intentionally excludes .env, virtual environments, caches, and Git metadata.
[CmdletBinding()]
param(
    [string]$OutputPath,
    [switch]$IncludeEnv
)

$ErrorActionPreference = "Stop"
$sourceRoot = $PSScriptRoot
if (-not $OutputPath) {
    $OutputPath = Join-Path $sourceRoot "TestPageOCRHelper-source.zip"
}
$staging = Join-Path ([System.IO.Path]::GetTempPath()) ("test-page-ocr-helper-" + [guid]::NewGuid())
$packageRoot = Join-Path $staging "TestPageOCRHelper"
$excluded = @(".env", ".venv", "__pycache__", ".git", "dist", "build", "clipboard_test.log", "TestPageOCRHelper-source.zip")
if ($IncludeEnv) {
    if (-not (Test-Path (Join-Path $sourceRoot ".env"))) {
        throw "-IncludeEnv was requested but no .env file exists."
    }
    $excluded = $excluded | Where-Object { $_ -ne ".env" }
    Write-Warning "This archive contains .env API keys. Keep it private and never upload it to public storage."
}

try {
    New-Item -ItemType Directory -Path $packageRoot -Force | Out-Null
    Get-ChildItem -LiteralPath $sourceRoot -Force | Where-Object {
        $excluded -notcontains $_.Name -and $_.Extension -ne ".zip"
    } |
        Copy-Item -Destination $packageRoot -Recurse -Force
    if (Test-Path $OutputPath) { Remove-Item -LiteralPath $OutputPath -Force }
    Compress-Archive -Path $packageRoot -DestinationPath $OutputPath -CompressionLevel Optimal
    Write-Host "Created release archive: $OutputPath" -ForegroundColor Green
} finally {
    if (Test-Path $staging) { Remove-Item -LiteralPath $staging -Recurse -Force }
}
