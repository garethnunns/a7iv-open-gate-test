@echo off
set "VERSION=2.1"
title A7 IV put back 3:2 XML sidecar + AVC level fix - kit %VERSION%
rem Sony A7 IV (firmware 6.02): put back xml3x2_v1 (restores hook 0x252fdc FIRST, then AVC level and cave in libmpr.so).
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Python environment missing: run setup.cmd first.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" -I -B "tools\camera_tests\CT6_memory_read_check\open_gate_apply.py" --xml3x2-putback %*
echo.
pause
