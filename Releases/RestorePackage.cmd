@echo off
setlocal
set "PSModulePath="
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0RestorePackage.ps1" -Extract
if errorlevel 1 (
  echo Package restore failed. See the message above.
  pause
  exit /b 1
)
echo Package is ready. Open PortSim-v1.2.1-Windows-x64 and run StartPortSim.cmd.
pause
