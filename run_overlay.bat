@echo off
cd /d "%~dp0"
call .venv\Scripts\activate.bat
python overlay.py -w 150 -H 30 -c 30 -o .3 -f test.txt -r -nc
pause
