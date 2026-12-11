@echo off
cd /d "%~dp0"
where node >nul 2>&1 || (echo Install Node.js 22 or newer first.& pause & exit /b 1)
call npm install || (pause & exit /b 1)
call npm run build:native
if errorlevel 1 echo C build unavailable. JS decoder remains available. Install Visual Studio C++ Build Tools and Python to build native.
call npm test
pause
