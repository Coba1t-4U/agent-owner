@echo off
rem Launch the DSH-based desktop app (Electron shell).
setlocal
set "APP_DIR=%~dp0"
if "%APP_DIR:~-1%"=="\" set "APP_DIR=%APP_DIR:~0,-1%"
set "ELECTRON=%APP_DIR%\app\electron\node_modules\electron\dist\electron.exe"
if not exist "%ELECTRON%" (
  echo [ERROR] Electron not installed. Run:
  echo   cd app\electron ^&^& npm install
  pause
  exit /b 1
)
set "PATH=C:\Program Files\nodejs;%PATH%"
start "" /d "%APP_DIR%" "%ELECTRON%" "%APP_DIR%\app\electron"
exit /b 0
