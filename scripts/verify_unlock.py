import os
import sys
import json
import time
import warnings
warnings.filterwarnings("ignore", category=UserWarning)
import torch

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASELINE_JSON = os.path.join(SCRIPT_DIR, "baseline_results.json")
POST_JSON = os.path.join(SCRIPT_DIR, "post_unlock_results.json")

def benchmark_gemm(dtype, M, N, K, warmup=15, iterations=50):
    device = torch.device('cuda:0')
    a = torch.randn(M, K, dtype=dtype, device=device)
    b = torch.randn(K, N, dtype=dtype, device=device)

    for _ in range(warmup):
        c = torch.matmul(a, b)
    torch.cuda.synchronize()

    start_event = torch.cuda.Event(enable_timing=True)
    end_event = torch.cuda.Event(enable_timing=True)

    start_event.record()
    for _ in range(iterations):
        c = torch.matmul(a, b)
    end_event.record()
    torch.cuda.synchronize()

    elapsed_ms = start_event.elapsed_time(end_event) / iterations
    elapsed_sec = elapsed_ms / 1000.0

    flops = 2.0 * M * N * K
    tflops = (flops / elapsed_sec) / 1e12

    return {
        "M": M,
        "N": N,
        "K": K,
        "latency_ms": round(elapsed_ms, 3),
        "tflops": round(tflops, 2)
    }

def main():
    if not torch.cuda.is_available():
        print("[ERROR] CUDA is not available! Ensure you have an NVIDIA GPU and proper drivers installed.")
        sys.exit(1)

    device_name = torch.cuda.get_device_name(0)
    cap = torch.cuda.get_device_capability(0)

    print("=" * 80)
    print(f"GPU TENSOR CORE VERIFICATION BENCHMARK")
    print(f"Device: {device_name} (Compute Capability {cap[0]}.{cap[1]})")
    print(f"PyTorch: {torch.__version__} | CUDA: {torch.version.cuda}")
    print("=" * 80)

    # Load baseline if available
    baseline_data = {}
    has_baseline = os.path.exists(BASELINE_JSON)
    if has_baseline:
        try:
            with open(BASELINE_JSON, "r") as f:
                baseline_data = json.load(f)
        except Exception:
            has_baseline = False

    sizes = [(2048, 2048, 2048), (4096, 4096, 4096), (8192, 8192, 8192)]
    dtypes = [
        ("FP16", torch.float16),
        ("BF16", torch.bfloat16),
        ("FP32", torch.float32)
    ]

    current_results = {
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "device": device_name,
        "compute_capability": f"{cap[0]}.{cap[1]}",
        "pytorch": torch.__version__,
        "cuda": torch.version.cuda,
        "benchmarks": {}
    }

    if has_baseline:
        print(f"{'Precision':<8} | {'Matrix Size':<16} | {'Baseline (TF)':<14} | {'Current (TF)':<14} | {'Change (%)':<12}")
    else:
        print(f"{'Precision':<8} | {'Matrix Size':<16} | {'Latency (ms)':<14} | {'Throughput (TFLOPS)':<20}")
    print("-" * 80)

    for dtype_name, dtype in dtypes:
        current_results["benchmarks"][dtype_name] = []
        baseline_list = baseline_data.get("benchmarks", {}).get(dtype_name, [])

        for idx, (M, N, K) in enumerate(sizes):
            res = benchmark_gemm(dtype, M, N, K)
            current_results["benchmarks"][dtype_name].append(res)

            curr_tf = res["tflops"]

            if has_baseline:
                base_tf = baseline_list[idx]["tflops"] if idx < len(baseline_list) else None
                if base_tf and base_tf > 0:
                    delta = ((curr_tf - base_tf) / base_tf) * 100.0
                    delta_str = f"+{delta:.1f}%" if delta >= 0 else f"{delta:.1f}%"
                    base_str = f"{base_tf:.2f}"
                else:
                    base_str = "N/A"
                    delta_str = "N/A"
                print(f"{dtype_name:<8} | {f'{M}x{N}x{K}':<16} | {base_str:<14} | {curr_tf:<14.2f} | {delta_str:<12}")
            else:
                print(f"{dtype_name:<8} | {f'{M}x{N}x{K}':<16} | {res['latency_ms']:<14.3f} | {curr_tf:<20.2f}")

    print("-" * 80)
    
    # Save results
    save_path = POST_JSON if has_baseline else BASELINE_JSON
    with open(save_path, "w") as f:
        json.dump(current_results, f, indent=2)
    print(f"[+] Benchmark results saved to: {save_path}")

if __name__ == "__main__":
    main()
