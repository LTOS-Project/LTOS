@echo off
setlocal
set "NoDefaultCurrentDirectoryInExePath=1"
where.exe py.exe >nul 2>nul
if errorlevel 1 goto python
py.exe -3 -I -B "%~dp0start.py" %*
goto end
:python
where.exe python.exe >nul 2>nul
if errorlevel 1 goto missing
python.exe -I -B "%~dp0start.py" %*
goto end
:missing
echo Please install Python 3.10+ from https://www.python.org/downloads/ and QEMU x86_64.
pause
exit /b 1
:end
set "status=%errorlevel%"
if not "%status%"=="0" pause
exit /b %status%
