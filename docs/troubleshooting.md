# Troubleshooting & FAQ

### Q1: Does this modify or flash my GPU's VBIOS?
**No.** This tool does **not** flash the physical firmware of your graphics card. It executes in volatile memory during the early UEFI boot phase. Powering down or rebooting normally without the USB stick returns the card 100% back to its factory default state.

---

### Q2: Why does Secure Boot need to be disabled?
`BOOTX64.EFI` is an open-source, community-compiled UEFI DXE binary. Because it is not signed with Microsoft's official Third-Party UEFI CA key, motherboard UEFI firmware with Secure Boot enabled will block it from loading. Disabling Secure Boot in your motherboard BIOS settings allows the USB EFI binary to run.

---

### Q3: How do anti-cheat games (Valorant, Call of Duty, EA FC) behave?
Games that enforce kernel-level anti-cheat (e.g. Riot Vanguard for *Valorant*, Ricochet for *CoD*, EA Anti-Cheat) often require **Secure Boot: ENABLED** in Windows 11.
* **When you want to play competitive games:** Turn on your PC normally without the USB. Re-enable Secure Boot in BIOS if required.
* **When you want to run AI workloads:** Boot via `F12` with the USB plugged in to enjoy full unlocked Tensor Core speeds.

---

### Q4: The screen blacked out or paused for a few seconds during boot. Is that normal?
**Yes.** During the unlock sequence, the tool detaches the Graphics Output Protocol (GOP) handle to perform the PCIe Function Level Reset (FLR) and re-connects the display driver. A brief 1–2 second flicker or black screen is completely expected.

---

### Q5: How do I make the unlock boot completely automatically?
Place an empty text file named **`i_know_what_i_am_doing.txt`** containing the number `5` in the root of your FAT32 USB drive:
```cmd
echo 5 > X:\i_know_what_i_am_doing.txt
```
When this marker file is present, the loader displays a 5-second automatic countdown and proceeds without requiring you to press Space or Enter.

---

### Q6: How do I verify that the unlock is active from inside Windows?
1. **PyTorch GEMM Benchmark (Recommended):**
   Run the included benchmark script:
   ```cmd
   scripts\run_benchmark.bat
   ```
   Look for the FP16 / BF16 throughput lines jumping to ~1.7x - 1.9x of stock speed.

2. **Register Verification (`ssdiag`):**
   Open an Administrator Command Prompt and run:
   ```cmd
   scripts\ssdiag-x86_64-windows.exe
   ```
   Look for:
   ```text
   VERDICT [ampere/ada]: UNLOCKED
   SS0 = 0x88888888, SS1 = 0x8
   ```
