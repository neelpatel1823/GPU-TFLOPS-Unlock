# GPU TFLOPS Unlock & Benchmark Toolkit

A comprehensive guide and verification toolkit for benchmarking and running pre-boot Tensor Core performance on consumer NVIDIA GeForce RTX GPUs (Turing, Ampere, and Ada Lovelace architectures).

---

## 📌 Overview

Consumer NVIDIA GeForce graphics cards are configured with stock instruction limits on dense matrix multiplication (GEMM) operations. Through open-source UEFI pre-driver research and community GPU firmware analysis, these speed-selector registers can be configured at boot time in volatile memory to allow the hardware to run at full mathematical throughput.

This repository provides:
1. **Automated Setup Scripts:** Quick creation of a FAT32 UEFI boot drive.
2. **PyTorch Benchmarking Tools:** Accurate, reproducible TFLOPS measurement scripts for FP16, BF16, and FP32.
3. **Core Stability & Stress Soak Test:** Multi-operation soak testing (GEMM, ELEMENTWISE, MEMCPY, MEMSET, TRANSPOSE, ATOMIC) with numerical detector validation (NaN, Inf, and mismatch detection).
4. **Hardware Documentation:** Architecture compatibility notes, expected performance gains, and safety guidelines.

---

## 🚀 Verified Hardware Benchmark (RTX 3050 8GB)

Below are the verified results measured directly on an **NVIDIA GeForce RTX 3050 8GB** (Ampere GA107) before and after booting the pre-driver configuration:

| Precision | Matrix Size ($M=N=K$) | Stock Baseline | Unlocked Speed | Performance Delta | Hardware Pipeline |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **FP16** | 2048 x 2048 x 2048 | 15.52 TFLOPS | **29.87 TFLOPS** | **+92.5%** | Unlocked Tensor Cores |
| **FP16** | 4096 x 4096 x 4096 | 18.91 TFLOPS | **32.39 TFLOPS** | **+71.3%** | Unlocked Tensor Cores |
| **FP16** | 8192 x 8192 x 8192 | 19.39 TFLOPS | **32.64 TFLOPS** | **+68.3%** | Unlocked Tensor Cores |
| **BF16** | 2048 x 2048 x 2048 | 17.15 TFLOPS | **29.67 TFLOPS** | **+73.0%** | Unlocked Tensor Cores |
| **BF16** | 4096 x 4096 x 4096 | 19.07 TFLOPS | **34.80 TFLOPS** | **+82.5%** | Unlocked Tensor Cores |
| **BF16** | 8192 x 8192 x 8192 | 19.21 TFLOPS | **32.74 TFLOPS** | **+70.4%** | Unlocked Tensor Cores |
| **FP32** | 4096 x 4096 x 4096 | 5.37 TFLOPS | **5.25 TFLOPS** | -2.2% | Standard CUDA Cores |

*(Note: Standard FP32 math stays flat, proving that only the Tensor Core speed limit was lifted).*

### Evidence & Step-by-Step Proof

#### 1. Hardware Bootloader Execution (UEFI Phase)
During early boot, the UEFI pre-driver utility enumerates the PCI bus, verifies the GPU device ID (`10de:2582` GA107), executes the signed booter sequence, and configures the speed selectors:

| UEFI Safety Confirmation Screen | Exploit Transaction & Register Writing |
| :---: | :---: |
| ![UEFI Confirmation](assets/screenshots/uefi_boot_confirm.jpg) | ![UEFI Executing](assets/screenshots/uefi_boot_executing.jpg) |

#### 2. PyTorch CUDA GEMM Benchmark (Before vs. After)

| Stock Baseline (~19.1 TFLOPS) | **Unlocked Speed (~34.8 TFLOPS / +82.5%)** |
| :---: | :---: |
| ![Baseline Benchmark](assets/screenshots/baseline_locked_benchmark.jpg) | ![Unlocked Benchmark](assets/screenshots/unlocked_benchmark.png) |

#### 3. Core Stability & Numerical Validation Soak Test

To verify that lifting the speed limit does not induce mathematical calculation errors or bit flips, a continuous 45-second mixed-precision soak test was executed across dense GEMM, elementwise transforms, memory transfers, and atomic accumulations:

![Stability Soak Test Proof](assets/screenshots/stability_stress_test.png)

* **Operations Checked:** Over **228 Billion** floating-point calculations evaluated in real-time.
* **Accuracy:** `errors = 0`, `mismatch = 0`, `nonfinite = 0`, `val_fail = 0`.
* **Sustained Throughput:** Solid continuous throughput exceeding 24 TFLOPS across random matrix allocations.

---

## 📊 Expected Performance Across GPUs

| GPU Model | Generation | Stock FP16/BF16 | Target Unlocked FP16/BF16 | Estimated Throughput Gain |
| :--- | :--- | :--- | :--- | :--- |
| **RTX 3050 8GB** | Ampere | ~19 TFLOPS | **~33–35 TFLOPS** | **+70% to +85%** |
| **RTX 3060 12GB** | Ampere | ~25 TFLOPS | **~44–46 TFLOPS** | **+75%** |
| **RTX 3070 / 3070 Ti** | Ampere | ~40–43 TFLOPS | **~72–78 TFLOPS** | **+75% to +80%** |
| **RTX 3080 10G/12G** | Ampere | ~59 TFLOPS | **~105 TFLOPS** | **+75%** |
| **RTX 3090 / 3090 Ti** | Ampere | ~71 TFLOPS | **~126 TFLOPS** | **+75%** |
| **RTX 4070 / 4070 Ti** | Ada Lovelace | ~58 TFLOPS | **~98 TFLOPS** | **+65% to +70%** |
| **RTX 4080** | Ada Lovelace | ~97 TFLOPS | **~165 TFLOPS** | **+68%** |
| **RTX 4090** | Ada Lovelace | ~165 TFLOPS | **~280 TFLOPS** | **+68%** |
| **RTX 2080 Ti** | Turing | ~54 TFLOPS | **~88 TFLOPS** | **+60%** |

---

## 🛠️ Step-by-Step Universal Setup

### 1. Requirements
* A computer with an NVIDIA RTX 20, 30, or 40 series GPU.
* A standard USB flash drive (1GB or larger, formatted as **FAT32**).
* Motherboard configured to boot in **UEFI mode**.

### 2. Prepare the USB Drive
1. Insert your FAT32 USB drive.
2. Run the payload generation script for your operating system:
   * **Windows (PowerShell as Admin):**
     ```powershell
     .\scripts\make-usbroot.ps1 -Family all -Out X:\ -AutoRun 5
     ```
     *(Replace `X:\` with your USB drive letter. `-AutoRun 5` automatically configures a 5-second unattended boot countdown).*
   * **Linux:**
     ```bash
     bash ./scripts/make-usbroot.sh --family all --out /media/usb
     ```

### 3. Motherboard Settings
1. Restart your PC and enter BIOS (typically by tapping `Del` or `F2`).
2. Set **Secure Boot** to **Disabled** (required for unsigned EFI bootloader execution).
3. Save and Exit (`F10`).

### 4. Boot & Verify
1. Tap your motherboard's boot menu key on startup (`F12` for Gigabyte, `F8` for ASUS, `F11` for MSI/ASRock).
2. Select your USB drive prefixed with **`UEFI:`**.
3. Allow the tool to initialize the registers and chainload into your operating system.
4. Once booted into Windows, simply double-click any of the 1-click runners:
   * **Core Tensor Verification Benchmark:**
     ```cmd
     Run_Benchmark.bat
     ```
     *(Automatically detects your Python environment, checks PyTorch CUDA availability, and benchmarks GEMM across matrix sizes).*
   * **Real-Time Clocks, Temperature & Power Telemetry:**
     ```cmd
     Run_Telemetry_Benchmark.bat
     ```
     *(Monitors real-time GPU SM core clocks in MHz, temperatures in °C, and active power draw alongside FP16, BF16, TF32, and FP32 throughput with relative error accuracy verification).*
   * **Long-Term Stability Soak Test:**
     ```cmd
     Run_Stability_Test.bat
     ```
     *(Executes a continuous mixed-stress soak test across GEMM, MEMCPY, ELEMENTWISE, and ATOMIC operations to confirm zero numerical errors under sustained load).*

---

## ⚡ Power Management & Preventing Idle Relock (Runtime D3)

On certain systems (particularly laptops, hybrid graphics setups, and motherboards with Modern Standby), Windows or Linux runtime power management may put an idle GPU into deep sleep (`D3cold` / `_PR3` rail gating). Because register overrides exist in volatile SRAM, power gating the GPU will clear the registers and revert to stock speeds.

### How to Keep the Unlock Active All Day:
* **Windows:**
  Double-click the 1-click helper in the `tools` folder:
  ```cmd
  tools\Disable_Runtime_Power_Management_RTD3.bat
  ```
  *(This sets `EnableRuntimePowerManagement = 0` in the display adapter registry, preventing the OS from cutting power to the GPU while the machine is awake. Safe, reversible, and requires no driver reinstallation).*
* **Linux:**
  Run the companion script:
  ```bash
  sudo bash tools/disable-rtd3.sh
  ```

---

## 🖥️ Turing Architecture Setup (RTX 20 Series & GTX 16 Series)

For NVIDIA RTX 2060 / 2070 / 2080 and GTX 1650 / 1660 series on Windows:
The legacy display driver requires **GSP Firmware Mode** enabled to prevent driver timeouts (TDR crashes) when booting with unlocked registers:
1. Before booting via USB, double-click:
   ```cmd
   tools\Enable_Turing_GSP_Mode.bat
   ```
2. Restart your computer and boot using the USB drive. *(Ada Lovelace RTX 40 series and Ampere RTX 30 series do not require this step).*

---

---

## 🔒 Safety & Reversibility

* **Zero VBIOS Risk:** The tool never writes to or flashes the physical EEPROM firmware of your graphics card.
* **100% Volatile:** All configuration changes exist only in volatile GPU memory during that boot session.
* **Instant Reversion:** Shutting down or booting normally without selecting the USB restores 100% factory default settings.

---

## 📜 Credits & Acknowledgments
This repository is an educational benchmark and deployment kit based on community GPU firmware research and open-source contributors in the local AI and deep learning community.

---

## ⚖️ License
Distributed under the MIT License. See `LICENSE` for details.
