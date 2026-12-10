@echo off
set "VERSION=2.1"
title A7 IV 3:2 XML sidecar + AVC level fix - kit %VERSION%
rem Sony A7 IV (firmware 6.02): scoped 3:2 NRT XML sidecar + Long-GOP AVC level fix (xml3x2_v1).
rem OFFLINE-EMULATED ONLY - NOT YET RUN ON PHYSICAL A7 IV HARDWARE (identical mechanism hardware-proven on ZV-E1 2.02).
rem Writes TEMPORARY bytes into libmpr.so RAM (cave at 0x6e1c0 FIRST, AVC level at 0x222750 SECOND, hook at 0x252fdc LAST).
rem Put back with xml3x2_putback.cmd or a 10-second cold boot (battery out).
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Python environment missing: run setup.cmd first.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" -I -B "tools\camera_tests\CT6_memory_read_check\open_gate_apply.py" --xml3x2-only %*
echo.
pause
