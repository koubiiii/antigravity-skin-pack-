@echo off
chcp 65001 >nul
setlocal

where python >nul 2>&1
if %errorlevel%==0 (
  set "PY=python"
) else (
  where py >nul 2>&1
  if %errorlevel%==0 (
    set "PY=py -3"
  ) else (
    echo [ERROR] Python 3 not found. Please install Python 3.10+ from Microsoft Store or python.org.
    pause
    exit /b 1
  )
)

tasklist /FI "IMAGENAME eq Antigravity.exe" 2>nul | find /I "Antigravity.exe" >nul
if %errorlevel%==0 (
  echo [Notice] Antigravity.exe is still running ^(app.asar may be locked^).
  echo Please close Antigravity, or press Enter to force-close remaining background processes and continue...
  pause >nul
  taskkill /F /IM Antigravity.exe >nul 2>&1
  taskkill /F /IM language_server.exe >nul 2>&1
  timeout /t 2 /nobreak >nul
)

if "%~1"=="" (
  %PY% -u "%~dp0hakimi_theme_patch.py" uninstall
) else (
  %PY% -u "%~dp0hakimi_theme_patch.py" uninstall "%~1"
)
echo.
pause
