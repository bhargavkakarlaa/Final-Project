@echo off
setlocal
cd /d "%~dp0"
if not exist "main.py" (
    echo Place this file inside the GrowthExplorer folder beside main.py.
    goto fail
)
if not exist "simulations\audio\welcome.wav" (
    echo Audio assets missing. Extract the complete project first.
    goto fail
)
if not exist ".venv\Scripts\python.exe" (
    where py >nul 2>&1
    if errorlevel 1 (
        python -m venv .venv
    ) else (
        py -3 -m venv .venv
    )
    if errorlevel 1 goto fail
)
".venv\Scripts\python.exe" -m pip install -r requirements.txt -r requirements-build.txt
if errorlevel 1 goto fail
".venv\Scripts\python.exe" -m PyInstaller --noconfirm --clean --onefile --windowed --name GrowthExplorer --add-data "simulations/audio:simulations/audio" --hidden-import PySide6.QtMultimedia --hidden-import PySide6.QtTextToSpeech main.py
if errorlevel 1 goto fail
if not exist "dist\GrowthExplorer.exe" goto fail
echo.
echo SUCCESS: %CD%\dist\GrowthExplorer.exe
echo Test the executable before distributing it. No Python installation is needed on the target PC.
explorer "%CD%\dist"
pause
exit /b 0
:fail
echo Build failed or required files are missing. Check the messages above.
pause
exit /b 1
