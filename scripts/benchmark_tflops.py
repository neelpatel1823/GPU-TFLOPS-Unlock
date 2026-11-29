import os
import time
import json
import sys
import torch

def benchmark_gemm(dtype, M, N, K, warmup=15, iterations=50):
    device = torch.device('cuda:0')
    a = torch.randn(M, K, dtype=dtype, device=device)
    b = torch.randn(K, N, dtype=dtype, device=device)

    # Warmup
    for _ in range(warmup):
        c = torch.matmul(a, b)
    torch.cuda.synchronize()

    # Benchmark using CUDA Events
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

    device_name = torch.cuda.get_device_name(0)
    cap = torch.cuda.get_device_capability(0)
    print(f"Device: {device_name} (Compute Capability {cap[0]}.{cap[1]})")
    print(f"PyTorch Version: {torch.__version__}")
    print(f"CUDA Version: {torch.version.cuda}")
    print(f"cuDNN: {torch.backends.cudnn.version()}")
    print("-" * 65)

    sizes = [(2048, 2048, 2048), (4096, 4096, 4096), (8192, 8192, 8192)]
    results = {
        "device": device_name,
        "compute_capability": f"{cap[0]}.{cap[1]}",
        "pytorch": torch.__version__,
        "cuda": torch.version.cuda,
        "benchmarks": {}
    }

    dtypes = [
        ("FP16", torch.float16),
        ("BF16", torch.bfloat16),
        ("FP32", torch.float32)
    ]

    print(f"{'Precision':<10} | {'Matrix Size (M=N=K)':<20} | {'Avg Latency (ms)':<16} | {'Throughput (TFLOPS)':<20}")
    print("-" * 75)

    for dtype_name, dtype in dtypes:
        results["benchmarks"][dtype_name] = []
        for M, N, K in sizes:
            res = benchmark_gemm(dtype, M, N, K)
            results["benchmarks"][dtype_name].append(res)
            print(f"{dtype_name:<10} | {f'{M}x{N}x{K}':<20} | {res['latency_ms']:<16.3f} | {res['tflops']:<20.2f}")

    print("-" * 75)
    
    output_json = os.path.join(os.path.dirname(os.path.abspath(__file__)), "baseline_results.json")
    with open(output_json, "w") as f:
        json.dump(results, f, indent=2)
    print(f"Results saved to {output_json}")

if __name__ == "__main__":
    main()
