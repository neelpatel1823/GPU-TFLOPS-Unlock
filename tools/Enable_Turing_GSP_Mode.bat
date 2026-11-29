@echo off
title Enable GSP Mode for RTX 20 / GTX 16 Series
echo ========================================================
echo   Enable GSP Firmware Mode for Turing Cards
echo   (Required for RTX 2060/2070/2080 and GTX 1650/1660)
echo ========================================================
echo.
echo Requesting Administrator privileges to set EnableGpuFirmware=1...
powershell -Command "Start-Process powershell -ArgumentList '-ExecutionPolicy Bypass -NoExit -File \"\"%~dp0enable-turing-unlock.ps1\"\"' -Verb RunAs"
echo.
pause
