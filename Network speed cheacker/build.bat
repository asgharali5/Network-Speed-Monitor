@echo off
echo Installing required packages...
python -m pip install --upgrade pip
python -m pip install psutil pyinstaller

echo.
echo Building EXE...
python -m PyInstaller --onefile --noconsole --name "NetSpeedMonitor" netspeed.py

echo.
echo Done! EXE is in: dist\NetSpeedMonitor.exe
pause
