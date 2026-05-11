@echo off
setlocal
set SCRIPT_DIR=%~dp0

powershell -NoProfile -ExecutionPolicy Bypass -File "%SCRIPT_DIR%scripts\launch_gui.ps1" -BindHost 0.0.0.0 -NoBrowser
set EXIT_CODE=%ERRORLEVEL%

if not "%EXIT_CODE%"=="0" (
  echo.
  echo Browser UI launch failed. Please read the message above.
  echo.
  pause
)

endlocal & exit /b %EXIT_CODE%
