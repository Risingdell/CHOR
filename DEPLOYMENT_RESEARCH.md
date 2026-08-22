# Authorized Research Framework Deployment

This package is for authorized internal security research on managed systems. The executable is intentionally console-visible and clearly named so researchers and administrators can identify it while it runs.

## Build

1. Use Windows with Python 3.11 or newer.
2. From the project root, install runtime and build dependencies:

   ```powershell
   python -m pip install -r requirements.txt
   python -m pip install pyinstaller
   ```

3. Run the verification script:

   ```powershell
   python verify_research.py
   ```

4. Build the standalone executable:

   ```powershell
   python build.py
   ```

5. Confirm these outputs exist:
   - `dist/AuthorizedResearchFramework.exe`
   - `dist/AuthorizedResearchFramework-windows.zip`

The build script removes the temporary `build/` directory and generated `.spec` file. Keep the executable and ZIP package; do not distribute `.env` files or API credentials.

## Clean-System Test

1. Use a disposable, authorized Windows test machine or VM.
2. Copy the ZIP package and extract it to a new directory.
3. Run the executable from PowerShell so output is visible:

   ```powershell
   .\AuthorizedResearchFramework.exe --list
   .\AuthorizedResearchFramework.exe --category input --json
   .\AuthorizedResearchFramework.exe --save
   ```

4. Confirm that the category list contains process, network, screen, clipboard, config, input, filesystem, and window.
5. Open the generated report and confirm it contains category results and `RESEARCH COMPLETE`.
6. Run watch mode briefly, then stop it with `Ctrl+C`:

   ```powershell
   .\AuthorizedResearchFramework.exe --watch --category process --interval 5
   ```

## Module Validation

Run the source verification on the build machine:

```powershell
python verify_research.py
python -m unittest discover -s tests -v
```

The checks must show 8/8 modules loaded and 41/41 tests passing. The full runner can also be exercised from source:

```powershell
python run_research.py --save
python run_research.py --json
```

These modules inspect only the metadata and approved paths described in their documentation. They do not read clipboard contents, screen pixels, OCR text, or configuration-file contents.

## Release Controls

- Obtain written authorization and define the approved machines, operators, and retention period.
- Review the detector signatures and endpoint lists before each research run.
- Distribute through a signed, access-controlled internal channel.
- Record the executable hash and release version.
- Keep credentials and `.env` files out of the package.
- Review generated reports for sensitive metadata before sharing them.
- Remove test artifacts and reports from temporary machines after the approved retention period.
- Treat alerts as research signals requiring review, not automatic proof of misconduct.
