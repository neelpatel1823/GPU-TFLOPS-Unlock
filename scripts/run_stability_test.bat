@echo off
title GPU Tensor Core Stability & Stress Soak Test
echo ========================================================
echo Starting 45-Second Mixed Stress & Stability Soak Test...
echo Operations: GEMM, ELEMENTWISE, MEMCPY, MEMSET, TRANSPOSE
echo Precisions: FP16 and BF16
echo ========================================================
echo.
call "C:\Users\Neel Patel\.gemini\antigravity\scratch\benchmark_env\Scripts\python.exe" "C:\Users\Neel Patel\.gemini\antigravity\scratch\GPU-TFLOPS-Unlock\scripts\stability_stress_bench.py" %1
echo.
pause
