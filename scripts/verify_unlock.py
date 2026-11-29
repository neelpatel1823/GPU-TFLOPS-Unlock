import os
import sys
import json
import time
import torch

BASELINE_JSON = "C:/Users/Neel Patel/.gemini/antigravity/scratch/baseline_results.json"
POST_JSON = "C:/Users/Neel Patel/.gemini/antigravity/scratch/post_unlock_results.json"
REPORT_MD = "C:/Users/Neel Patel/.gemini/antigravity/brain/6b798839-f2ac-4ff7-ad38-4448906a95b1/gpu_benchmark_report.md"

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
        print("CUDA is not available!")
        sys.exit(1)

    print("=" * 80)
    print("NVIDIA RTX 3050 - POST-UNLOCK TENSOR CORE VERIFICATION BENCHMARK")
    print(f"Device: {torch.cuda.get_device_name(0)}")
    print("=" * 80)

    # Load baseline
    baseline_data = {}
    if os.path.exists(BASELINE_JSON):
        with open(BASELINE_JSON, "r") as f:
            baseline_data = json.load(f)
    else:
        print("[Warning] baseline_results.json not found. Proceeding without baseline delta.")

    sizes = [(2048, 2048, 2048), (4096, 4096, 4096), (8192, 8192, 8192)]
    dtypes = [
        ("FP16", torch.float16),
        ("BF16", torch.bfloat16),
        ("FP32", torch.float32)
    ]

    post_results = {
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "device": torch.cuda.get_device_name(0),
        "benchmarks": {}
    }

    print(f"{'Precision':<8} | {'Matrix Size':<16} | {'Baseline (TF)':<14} | {'Current (TF)':<14} | {'Change (%)':<12}")
    print("-" * 80)

    for dtype_name, dtype in dtypes:
        post_results["benchmarks"][dtype_name] = []
        baseline_list = baseline_data.get("benchmarks", {}).get(dtype_name, [])

        for idx, (M, N, K) in enumerate(sizes):
            res = benchmark_gemm(dtype, M, N, K)
            post_results["benchmarks"][dtype_name].append(res)

            base_tf = baseline_list[idx]["tflops"] if idx < len(baseline_list) else None
            curr_tf = res["tflops"]

            if base_tf and base_tf > 0:
                delta = ((curr_tf - base_tf) / base_tf) * 100.0
                delta_str = f"+{delta:.1f}%" if delta >= 0 else f"{delta:.1f}%"
                base_str = f"{base_tf:.2f}"
            else:
                base_str = "N/A"
                delta_str = "N/A"

            print(f"{dtype_name:<8} | {f'{M}x{N}x{K}':<16} | {base_str:<14} | {curr_tf:<14.2f} | {delta_str:<12}")

    print("-" * 80)
    with open(POST_JSON, "w") as f:
        json.dump(post_results, f, indent=2)
    print(f"[+] Post-unlock results saved to: {POST_JSON}")

if __name__ == "__main__":
    main()
