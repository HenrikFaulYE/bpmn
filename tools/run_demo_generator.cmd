@echo off
setlocal
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0run_demo_generator.ps1" %*
if errorlevel 1 (
  echo Synthetic demo generation failed. See the error above.
  exit /b 1
)
echo Synthetic demo generation completed successfully.
endlocal
