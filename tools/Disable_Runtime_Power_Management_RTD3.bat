@echo off
title Disable NVIDIA Runtime D3 (Prevent GPU Relock on Idle)
echo ========================================================
echo   Disable Runtime D3 (RTD3) Power Management
echo   Keeps Tensor Core Unlock active across idle/sleep
echo ========================================================
echo.
echo Requesting Administrator privileges to update display registry...
powershell -Command "Start-Process powershell -ArgumentList '-ExecutionPolicy Bypass -NoExit -File \"\"%~dp0disable-rtd3.ps1\"\"' -Verb RunAs"
echo.
pause
