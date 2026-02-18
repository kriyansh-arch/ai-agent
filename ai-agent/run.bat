@echo off
cd /d "%~dp0"

REM Add Python Scripts to PATH for this window (stops the "not on PATH" warnings)
set "PATH=%PATH%;C:\Users\kriya\AppData\Local\Python\pythoncore-3.14-64\Scripts"

python -m pip install -r requirements.txt -q
echo.
echo Starting server at http://localhost:8000
echo Keep this window open. Then open or refresh: C:\Users\kriya\ai-agent\index.html
echo.
start http://localhost:8000
python main.py

REM If the server stops, keep window open so you can see any error
pause
