@echo off
setlocal

cd /d %~dp0\python

if not exist .venv (
  python -m venv .venv
)
call .\.venv\Scripts\activate.bat
pip install -r requirements.txt

python main.py

endlocal

