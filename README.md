# GPU TFLOPS Unlock & Benchmark Toolkit

An open-source pre-boot toolkit to unlock full Tensor Core mathematical throughput on consumer NVIDIA GeForce RTX GPUs (RTX 20, 30, and 40 series) with **0 VBIOS writes**.

---

[1. Verified Benchmark](#1-verified-benchmark-rtx-3050-8gb) · [2. Expected Gains](#2-expected-gains) · [3. Quick Setup](#3-quick-setup) · [4. System Tools](#4-system-tools) · [5. Safety](#5-safety--reversibility)

---

## 1. Verified Benchmark (RTX 3050 8GB)

Hardware measurements on **NVIDIA GeForce RTX 3050 8GB** (Ampere GA107) before and after booting the pre-driver configuration:

| Precision | Workload | Stock Baseline | Unlocked Speed | Performance Delta | Hardware Pipeline |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **BF16** | 4096 GEMM | 19.07 TFLOPS | **34.80 TFLOPS** | **+82.5%** | Unlocked Tensor Cores |
| **FP16** | 4096 GEMM | 18.19 TFLOPS | **33.76 TFLOPS** | **+78.5%** | Unlocked Tensor Cores |
| **FP32** | 4096 GEMM | 5.37 TFLOPS | **5.25 TFLOPS** | -2.2% (Flat) | Standard CUDA Cores |

### Verified Proof & Evidence

| Pre-Boot UEFI Execution | Benchmark Before vs. After (+82.5%) |
| :---: | :---: |
| ![UEFI Confirmation](assets/screenshots/uefi_boot_confirm.jpg) | ![Benchmark Proof](assets/screenshots/unlocked_benchmark.png) |

| 45-Second Mixed Stability Soak Test (>228 Billion Calculations Checked, 0 Errors) |
| :---: |
| ![Stability Test Proof](assets/screenshots/stability_stress_test.png) |

---

## 2. Expected Gains

| GPU Model | Architecture | Stock (FP16/BF16) | Unlocked (FP16/BF16) | Estimated Gain |
| :--- | :--- | :--- | :--- | :--- |
| **RTX 3050 8GB** | Ampere | ~19 TFLOPS | **~34 TFLOPS** | **+75% to +85%** |
| **RTX 3060 12GB** | Ampere | ~25 TFLOPS | **~45 TFLOPS** | **+75%** |
| **RTX 3070 / Ti** | Ampere | ~41 TFLOPS | **~75 TFLOPS** | **+80%** |
| **RTX 3080 10G/12G** | Ampere | ~59 TFLOPS | **~105 TFLOPS** | **+75%** |
| **RTX 3090 / Ti** | Ampere | ~71 TFLOPS | **~126 TFLOPS** | **+75%** |
| **RTX 4070 / Ti** | Ada Lovelace | ~58 TFLOPS | **~98 TFLOPS** | **+68%** |
| **RTX 4080** | Ada Lovelace | ~97 TFLOPS | **~165 TFLOPS** | **+68%** |
| **RTX 4090** | Ada Lovelace | ~165 TFLOPS | **~280 TFLOPS** | **+68%** |
| **RTX 2080 Ti** | Turing | ~54 TFLOPS | **~88 TFLOPS** | **+60%** |

---

## 3. Quick Setup

### Step 1: Prepare USB
* **1-Click Drag & Drop (Fastest):** Download [`GPU-Unlock-Prebuilt-USB-All-GPUs.zip`](https://github.com/neelpatel1823/GPU-TFLOPS-Unlock/releases/tag/v1.0.0) and extract all files directly onto a FAT32 USB drive (`X:\`).
* *Or build locally via script:* Run `.\scripts\make-usbroot.ps1 -Family all -Out X:\ -AutoRun 5` in PowerShell.

### Step 2: Motherboard Settings
* Enter BIOS (`Del` or `F2`) and set **Secure Boot** to **Disabled**.

### Step 3: Boot & Verify
1. Tap your boot menu key on startup (`F12` / `F8` / `F11`) and boot from the USB drive.
2. The pre-driver initializes volatile registers and automatically loads Windows in 5 seconds.
3. In Windows, double-click:
   * **`Run_Benchmark.bat`** — Verifies unlocked Tensor Core throughput.
   * **`Run_Telemetry_Benchmark.bat`** — Monitors live clocks, temperatures, power, and numerical accuracy.
   * **`Run_Stability_Test.bat`** — Continuous multi-op stress test.

---

## 4. System Tools

* **Prevent Idle Relock (Windows):** Run `tools\Disable_Runtime_Power_Management_RTD3.bat` to stop Windows from power-gating the GPU to `D3cold` sleep when idle.
* **Turing GPUs (RTX 20 / GTX 16):** Run `tools\Enable_Turing_GSP_Mode.bat` once before booting to enable GSP firmware mode.

---

## 5. Safety & Reversibility

* **Zero VBIOS Risk:** Never touches physical EEPROM firmware.
* **100% Volatile:** Register changes live only in volatile GPU SRAM.
* **Instant Reversion:** A normal reboot without selecting the USB restores 100% factory stock defaults.
