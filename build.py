"""Build a transparent standalone distribution of the research runner.

Usage:
    python build.py
    python build.py --python python

PyInstaller must be installed in the selected interpreter:
    python -m pip install pyinstaller
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parent
DIST_DIR = ROOT / "dist"
BUILD_DIR = ROOT / "build"
EXE_NAME = "AuthorizedResearchFramework.exe"
PACKAGE_NAME = "AuthorizedResearchFramework-windows.zip"


def run_build(python_executable: str) -> Path:
    dependency_check = subprocess.run(
        [python_executable, "-c", "import PyInstaller"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if dependency_check.returncode != 0:
        raise RuntimeError(
            f"PyInstaller is not installed for {python_executable}. "
            f"Install it with '{python_executable} -m pip install pyinstaller'."
        )
    command = [
        python_executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--clean",
        "--onefile",
        "--console",
        "--name",
        EXE_NAME.removesuffix(".exe"),
        "--hidden-import",
        "detectors",
        "--hidden-import",
        "detectors.clipboard_monitor",
        "--hidden-import",
        "detectors.config_detector",
        "--hidden-import",
        "detectors.filesystem_detector",
        "--hidden-import",
        "detectors.input_detector",
        "--hidden-import",
        "detectors.network_monitor",
        "--hidden-import",
        "detectors.process_monitor",
        "--hidden-import",
        "detectors.screen_capture_detector",
        "--hidden-import",
        "detectors.window_detector",
        "--hidden-import",
        "psutil",
        "--distpath",
        str(DIST_DIR),
        "--workpath",
        str(BUILD_DIR),
        str(ROOT / "run_research.py"),
    ]
    subprocess.run(command, cwd=ROOT, check=True)
    executable = DIST_DIR / EXE_NAME
    if not executable.is_file():
        raise RuntimeError(f"PyInstaller completed but did not create {executable}")
    return executable


def create_package(executable: Path) -> Path:
    package_path = DIST_DIR / PACKAGE_NAME
    if package_path.exists():
        package_path.unlink()
    files = [executable, ROOT / "DEPLOYMENT_RESEARCH.md", ROOT / "COMPLETION_REPORT.md"]
    with zipfile.ZipFile(package_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for file_path in files:
            if file_path.is_file():
                archive.write(file_path, file_path.name)
    return package_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build the authorized research framework distribution.")
    parser.add_argument("--python", default=sys.executable, help="Python interpreter containing PyInstaller.")
    args = parser.parse_args(argv)
    if not (ROOT / "run_research.py").is_file():
        parser.error("run_research.py is missing")

    try:
        executable = run_build(args.python)
        package = create_package(executable)
    except (FileNotFoundError, RuntimeError) as error:
        print(f"Build failed: {error}", file=sys.stderr)
        return 2
    except subprocess.CalledProcessError as error:
        print(f"PyInstaller failed with exit code {error.returncode}.", file=sys.stderr)
        return error.returncode or 1
    finally:
        if BUILD_DIR.exists():
            shutil.rmtree(BUILD_DIR)
        spec_file = ROOT / f"{EXE_NAME.removesuffix('.exe')}.spec"
        if spec_file.exists():
            spec_file.unlink()

    print(f"Executable: {executable}")
    print(f"Distribution package: {package}")
    print("Build workspace cleaned: build/ and the generated .spec file were removed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
