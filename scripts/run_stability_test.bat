@echo off
setlocal enabledelayedexpansion
title GPU Tensor Core Stability and Stress Soak Test

echo ========================================================
echo   GPU Tensor Core Stability and Stress Soak Test
echo   Testing Mixed GEMM, ELEMENTWISE, MEMCPY, MEMSET
echo ========================================================
echo.

:: 1. Search for Python executable
set "PYTHON_CMD="

:: Check local virtual environments first (relative to script location)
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

:: If not in a local virtual environment, check system PATH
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

:: Check if Python was found
if "%PYTHON_CMD%"=="" (
    echo [ERROR] Python was not found on your system!
    echo Please install Python 3.10+ from https://www.python.org/
    echo and ensure "Add Python to PATH" is checked during installation.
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
        echo Please manually run: pip install torch --index-url https://download.pytorch.org/whl/cu121
        echo.
        pause
        exit /b 1
    )
)

:: 3. Run stability stress test
echo [INFO] Running stability stress soak test on your GPU...
echo.
"%PYTHON_CMD%" "%~dp0stability_stress_bench.py" %*

echo.
pause
