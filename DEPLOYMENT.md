# Deploy to another Windows device

This release format contains the complete readable project source, not only an executable. It excludes only local secrets (`.env`), the virtual environment, caches, and Git metadata.

## Create the release archive

On the development machine, run:

```powershell
.\package-release.ps1
```

Upload `TestPageOCRHelper-source.zip` to a private release/download location. Do not upload `.env`.

## Personal-device release with your existing `.env`

If this ZIP is only for devices you personally control, create it with the same API keys and settings already configured:

```powershell
.\package-release.ps1 -IncludeEnv
```

This includes `.env` in the ZIP. Treat the resulting archive like a password: store it only in private encrypted storage and never commit or publish it. On the new device, add `-UsePackagedEnv` to the end of the one-line command below. The installer will copy the included `.env` and will not ask for the keys again.

## One-command install on a new device

Replace `YOUR_PRIVATE_ZIP_URL` with the direct HTTPS link to the archive:

```powershell
$zip="$env:TEMP\TestPageOCRHelper.zip"; $dir="$env:TEMP\TestPageOCRHelper"; Invoke-WebRequest "YOUR_PRIVATE_ZIP_URL" -OutFile $zip; Expand-Archive $zip -DestinationPath $dir -Force; & "$dir\TestPageOCRHelper\install.ps1"
```

For a personal-device archive made with `-IncludeEnv`, use:

```powershell
$zip="$env:TEMP\TestPageOCRHelper.zip"; $dir="$env:TEMP\TestPageOCRHelper"; Invoke-WebRequest "YOUR_PRIVATE_ZIP_URL" -OutFile $zip; Expand-Archive $zip -DestinationPath $dir -Force; & "$dir\TestPageOCRHelper\install.ps1" -UsePackagedEnv
```

The installer is visible. It installs Python and Tesseract through Windows Package Manager when absent, creates an isolated environment, installs Python packages, asks for a device-local Groq key, opens the region selector, and runs a setup check. A normal internet connection should complete this in roughly 6–8 minutes, with most time spent downloading Python packages and OCR software.

## Result

The full project is installed under `%LOCALAPPDATA%\TestPageOCRHelper`. Launch it later with:

```powershell
& "$env:LOCALAPPDATA\TestPageOCRHelper\.venv\Scripts\python.exe" "$env:LOCALAPPDATA\TestPageOCRHelper\app.py"
```

Use a private, HTTPS-protected download location you control. The one-line installer executes code from that location, so verify the URL and do not use a link supplied by an untrusted party.
