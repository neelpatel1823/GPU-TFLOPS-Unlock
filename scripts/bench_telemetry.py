import os
import sys
import time
import json
import warnings
import threading
import subprocess
import statistics
warnings.filterwarnings("ignore", category=UserWarning)

import torch

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_JSON = os.path.join(SCRIPT_DIR, "telemetry_results.json")

stop_sampling = False
samples = {"clock": [], "power": [], "temp": []}

def query_nvsmi():
    try:
        r = subprocess.run(
            ['nvidia-smi', '--query-gpu=clocks.sm,temperature.gpu,power.draw', '--format=csv,noheader,nounits'],
            capture_output=True, text=True, timeout=5
        )
        parts = [p.strip() for p in r.stdout.strip().split(',')]
        clock = int(parts[0]) if len(parts) > 0 and parts[0].isdigit() else None
        
        temp = None
        if len(parts) > 1:
            try:
                temp = float(parts[1])
            except ValueError:
                pass

        power = None
        if len(parts) > 2 and parts[2] != "[N/A]":
            try:
                power = float(parts[2])
            except ValueError:
                pass

        return clock, temp, power
    except Exception:
        pass
    return None, None, None

def sampler_thread():
    while not stop_sampling:
        c, t, p = query_nvsmi()
        if c is not None:
            samples["clock"].append(c)
        if t is not None:
            samples["temp"].append(t)
        if p is not None:
            samples["power"].append(p)
        time.sleep(0.1)

def run_bench(dtype_name, N=4096, iters=30, warmup=10):
    global stop_sampling
    samples["clock"] = []
    samples["temp"] = []
    samples["power"] = []

    dt_map = {
        "FP16": torch.float16,
        "BF16": torch.bfloat16,
        "TF32": torch.float32,
        "FP32": torch.float32
    }
    dt = dt_map[dtype_name]

    # Configure TF32 toggle
    torch.backends.cuda.matmul.allow_tf32 = (dtype_name == "TF32")
    torch.backends.cudnn.allow_tf32 = (dtype_name == "TF32")

    torch.manual_seed(42)
    device = torch.device('cuda:0')
    a = torch.randn(N, N, device=device, dtype=dt)
    b = torch.randn(N, N, device=device, dtype=dt)

    # Warmup
    for _ in range(warmup):
        _ = a @ b
    torch.cuda.synchronize()

    stop_sampling = False
    th = threading.Thread(target=sampler_thread, daemon=True)
    th.start()

    times = []
    c = None
    for _ in range(iters):
        torch.cuda.synchronize()
        t0 = time.perf_counter()
        c = a @ b
        torch.cuda.synchronize()
        t1 = time.perf_counter()
        times.append(t1 - t0)

    stop_sampling = True
    th.join(timeout=2)

    # Numerical verification against FP64 reference
    finite = bool(torch.isfinite(c).all().item())
    af = torch.randn(64, 512, device=device, dtype=dt)
    bf = torch.randn(512, 64, device=device, dtype=dt)
    ref = af.to(torch.float64) @ bf.to(torch.float64)
    got = (af @ bf).to(torch.float64)
    tol = 0.35 if dt in (torch.float16, torch.bfloat16) else 0.2
    rel_err = ((got - ref).abs() / (ref.abs() + 1.0)).max().item()
    status_ok = finite and (rel_err < tol)

    del a, b, c, af, bf, ref, got
    torch.cuda.empty_cache()

    t_median = statistics.median(times)
    tflops = (2.0 * (N ** 3) / t_median) / 1e12

    clk = samples["clock"] if samples["clock"] else [0]
    tm = samples["temp"] if samples["temp"] else [0.0]
    pw = samples["power"] if samples["power"] else []

    clk_med = int(statistics.median(clk))
    clk_max = max(clk)
    temp_med = statistics.median(tm)
    pw_med = statistics.median(pw) if pw else None
    pw_max = max(pw) if pw else None

    return {
        "precision": dtype_name,
        "latency_ms": round(t_median * 1000.0, 2),
        "tflops": round(tflops, 2),
        "clock_median_mhz": clk_med,
        "clock_max_mhz": clk_max,
        "temp_c": round(temp_med, 1),
        "power_median_w": round(pw_med, 1) if pw_med else "N/A",
        "power_max_w": round(pw_max, 1) if pw_max else "N/A",
        "relative_error": f"{rel_err:.4e}",
        "status": "PASS" if status_ok else "FAIL"
    }

def main():
    if not torch.cuda.is_available():
        print("[ERROR] CUDA is not available! Please verify GPU drivers.")
        sys.exit(1)

    props = torch.cuda.get_device_properties(0)
    device_name = props.name
    total_mem = props.total_memory / (1024 ** 3)

    print("=" * 100)
    print("  NVIDIA GPU TENSOR SPEED, CLOCK & TELEMETRY BENCHMARK")
    print(f"  Device: {device_name} ({total_mem:.1f} GB) | Compute Capability {props.major}.{props.minor}")
    print(f"  PyTorch: {torch.__version__} | CUDA: {torch.version.cuda}")
    print("=" * 100)
    print(f"{'Precision':<10} | {'Throughput':<15} | {'Latency':<12} | {'Core Clock (MHz)':<18} | {'Temp / Power':<16} | {'Status':<8}")
    print("-" * 100)

    results = []
    for dt_name in ["FP16", "BF16", "TF32", "FP32"]:
        res = run_bench(dt_name)
        results.append(res)
        clock_str = f"{res['clock_median_mhz']}/{res['clock_max_mhz']} MHz" if res['clock_max_mhz'] > 0 else "N/A"
        if res['power_median_w'] != "N/A":
            power_str = f"{res['temp_c']}C / {res['power_median_w']:.0f}W"
        else:
            power_str = f"{res['temp_c']} C"
        print(f"{res['precision']:<10} | {res['tflops']:>6.2f} TFLOPS   | {res['latency_ms']:>6.2f} ms    | {clock_str:>16}  | {power_str:>14}  | {res['status']:<8}")

    print("-" * 100)
    
    with open(OUT_JSON, "w") as f:
        json.dump({
            "device": device_name,
            "vram_gb": round(total_mem, 1),
            "results": results
        }, f, indent=2)
    print(f"[+] Detailed telemetry report saved to: {OUT_JSON}\n")

if __name__ == "__main__":
    main()
