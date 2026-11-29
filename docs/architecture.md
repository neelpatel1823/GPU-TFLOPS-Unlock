# Technical Architecture & How the Unlock Works

## 1. The NVIDIA Consumer Rate Limiter

On consumer GeForce graphics cards (Turing, Ampere, Ada Lovelace), NVIDIA enforces an artificial throttle on dense Tensor Core operations. 

While enterprise equivalents (such as the RTX A-series, A100, and Quadro RTX) compute FP16 and BF16 matrix math with FP32 accumulation at 2x rate, consumer GeForce GPUs are limited by internal registers (`SS0` and `SS1`) that halve the instruction issue rate to match standard single-precision FP32 throughput.

---

## 2. The Register Gate: `SS0`, `SS1`, and `FEAT_PLM`

* **`SS0` and `SS1` (Speed Selectors):** These registers govern whether Tensor Cores run at half rate (consumer default, e.g. `0x106062` / `0x7`) or full rate (`0x88888888` / `0x8`).
* **`FEAT_PLM` (Privilege Level Mask):** Controls write access to `SS0`/`SS1`. Under normal circumstances, the firmware closes this gate (`0x00000000` or `0xbadf5040`) before handing control to the OS driver. Once the official NVIDIA driver (`nvlddmkm.sys` on Windows or `nvidia.ko` on Linux) loads, the gate is permanently locked in hardware.

---

## 3. The UEFI Pre-Driver Execution Chain

`GPU-TFLOPS-Unlock` operates entirely in the **UEFI DXE (Driver Execution Environment)** boot phase before the operating system and its display driver load.

```mermaid
flowchart TD
    A["UEFI DXE Boot (USB: BOOTX64.EFI)"] --> B["Probe PCI Bus & Detect GPU Family"]
    B --> C["Detach Active Console (Mute GOP)"]
    C --> D["SEC2 Scrubber & Clean GFW Initialization"]
    D --> E["Execute Signed V67 Booter Payload"]
    E --> F["Write Speed Selectors: SS0=0x88888888, SS1=0x8"]
    F --> G["Trigger PCIe FLR (Function Level Reset)"]
    G --> H["Verify Register Survival & Reconnect GOP Console"]
    H --> I["Chainload OS (Windows Boot Manager / GRUB)"]
```

### Detailed Sequence:
1. **Console Detach:** The UEFI application detaches the active Graphics Output Protocol (GOP) handle to safely allow register access without display corruption.
2. **SEC2 Scrubber:** Initializes the GPU's security processor in a clean state.
3. **Signed Booter (V67 Payload):** Executes a signed microcode payload that temporarily opens the `FEAT_PLM` gate.
4. **Register Write:** Overwrites `SS0` with `0x88888888` and `SS1` with `0x8`.
5. **PCIe Function Level Reset (FLR):** Triggers an FLR reset to commit the changes while preserving the volatile register state across AON (Always-On) memory banks.
6. **Console Rebuild & OS Handoff:** Restores display output and chainloads the primary OS bootloader (`\EFI\MICROSOFT\BOOT\BOOTMGFW.EFI` on Windows or `grubx64.efi` on Linux).

---

## 4. Hardware Safety Guarantee

* **100% Non-Volatile Memory Safe:** The exploit modifies registers stored in volatile SRAM only. It does **not** write to or flash the physical EEPROM SPI flash chip containing the GPU's VBIOS.
* **Cryptographic Signatures Preserved:** Because no permanent ROM code is altered, NVIDIA's Falcon/GSP Hardware Root of Trust signature checks pass without error.
* **Power & Thermal Limits Enforced:** Hardware over-current protection (OCP), over-voltage protection (OVP), and thermal throttling mechanisms remain completely active and managed by the card's VBIOS.
