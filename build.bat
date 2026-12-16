@echo off
rem Requires: pip install pyinstaller
cd /d "%~dp0"
python -m PyInstaller --noconfirm --onefile --windowed --name IntegrityChecker --icon icon.ico --add-data "icon.ico;." --version-file version_info.txt integrity_gui.pyw
