@echo off
setlocal enabledelayedexpansion
title GPU Tensor Speed, Clock and Power Telemetry Benchmark

echo ========================================================
echo   GPU Tensor Speed, Clock and Power Telemetry Benchmark
echo   Measures TFLOPS, Core Clocks (MHz) and Power (Watts)
echo ========================================================
echo.

:: 1. Search for Python executable
set "PYTHON_CMD="

if exist "%~dp0..\..\benchmark_env\Scripts\python.exe" (
    set "PYTHON_CMD=%~dp0..\..\benchmark_env\Scripts\python.exe"
) else if exist "%~dp0..\benchmark_env\Scripts\python.exe" (
    set "PYTHON_CMD=%~dp0..\benchmark_env\Scripts\python.exe"
) else if exist "%~dp0..\venv\Scripts\python.exe" (
    set "PYTHON_CMD=%~dp0..\venv\Scripts\python.exe"
) else if exist "%~dp0..\.venv\Scripts\python.exe" (
    set "PYTHON_CMD=%~dp0..\.venv\Scripts\python.exe"
) else if exist "%~dp0benchmark_env\Scripts\python.exe" (
    set "PYTHON_CMD=%~dp0benchmark_env\Scripts\python.exe"
) else if exist "%~dp0venv\Scripts\python.exe" (
    set "PYTHON_CMD=%~dp0venv\Scripts\python.exe"
) else if exist "%~dp0.venv\Scripts\python.exe" (
    set "PYTHON_CMD=%~dp0.venv\Scripts\python.exe"
)

if "%PYTHON_CMD%"=="" (
    where python >nul 2>&1
    if not errorlevel 1 (
        set "PYTHON_CMD=python"
    ) else (
        where py >nul 2>&1
        if not errorlevel 1 (
            set "PYTHON_CMD=py"
        )
    )
)

if "%PYTHON_CMD%"=="" (
    echo [ERROR] Python was not found on your system!
    echo Please install Python 3.10+ from https://www.python.org/
    echo.
    pause
    exit /b 1
)

:: 2. Verify PyTorch is installed
"%PYTHON_CMD%" -c "import torch" >nul 2>&1
if errorlevel 1 (
    echo [INFO] PyTorch is not yet installed in your Python environment.
    echo Installing PyTorch with CUDA support automatically...
    echo.
    "%PYTHON_CMD%" -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121
    if errorlevel 1 (
        echo [ERROR] Failed to install PyTorch automatically.
        pause
        exit /b 1
    )
)

:: 3. Run telemetry benchmark
echo [INFO] Running telemetry benchmark with GPU power and clock monitoring...
echo.
"%PYTHON_CMD%" "%~dp0bench_telemetry.py"

echo.
pause
