"""
Build Stealth Executable - Single EXE, no console
"""

import PyInstaller.__main__
import os
import shutil
import glob

def clean_build():
    for d in ['build', 'dist']:
        if os.path.exists(d):
            shutil.rmtree(d)
    for f in glob.glob('*.spec'):
        os.remove(f)

def main():
    clean_build()
    
    PyInstaller.__main__.run([
        'app_stealth.py',
        '--onefile',
        '--noconsole',          # NO CONSOLE
        '--name=WindowsSystemHelper',
        '--add-data=stealth_config.py;.',
        '--add-data=core_stealth.py;.',
        '--hidden-import=requests',
        '--hidden-import=ctypes',
        '--hidden-import=winreg',
        '--hidden-import=base64',
        '--hidden-import=tkinter',
        '--collect-all=requests',
        '--clean',
        '--strip',
    ])
    
    print("✓ BUILD COMPLETE")
    print(f"EXE: {os.path.abspath('dist/WindowsSystemHelper.exe')}")

if __name__ == "__main__":
    main()