@echo off
setlocal

cd /d %~dp0\python

if not exist .venv (
  python -m venv .venv
)
call .\.venv\Scripts\activate.bat
pip install -r requirements.txt

REM Build onefile exe. We do not require native DLL if using gdigrab.
pyinstaller --noconfirm --clean --name ScreenRecorder --onefile --hidden-import screensnapper.capture --hidden-import screensnapper.recorder --hidden-import screensnapper.recorder_gdigrab --hidden-import screensnapper.ui main.py

echo EXE built at python\dist\ScreenRecorder.exe

endlocal

