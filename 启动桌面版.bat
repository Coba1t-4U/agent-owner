@echo off
rem Launch the native desktop client (Tk). ASCII only: cmd parses .bat in ANSI.
setlocal
set "APP_DIR=%~dp0"
if "%APP_DIR:~-1%"=="\" set "APP_DIR=%APP_DIR:~0,-1%"
set "PYW="
if exist "%APP_DIR%\.venv\Scripts\pythonw.exe" set "PYW=%APP_DIR%\.venv\Scripts\pythonw.exe"
if not defined PYW if exist "%USERPROFILE%\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\pythonw.exe" set "PYW=%USERPROFILE%\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\pythonw.exe"
if not defined PYW for %%P in (pythonw.exe) do if not defined PYW set "PYW=%%~$PATH:P"
if not defined PYW (
  echo [ERROR] pythonw.exe not found.
  pause
  exit /b 1
)
set "PYTHONIOENCODING=utf-8"
cd /d "%APP_DIR%"
start "" /d "%APP_DIR%" "%PYW%" -m rs_agent.desktop
exit /b 0
