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

%PY% -u "%~dp0hakimi_theme_patch.py" preview
echo.
pause
