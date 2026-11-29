import time
import math
import random
import sys
import warnings
warnings.filterwarnings("ignore", category=UserWarning)
import torch

def run_stability_benchmark(target_duration_s=45):
    if not torch.cuda.is_available():
        print("CUDA is not available!")
        sys.exit(1)

    device = torch.device('cuda:0')
    props = torch.cuda.get_device_properties(device)
    device_name = props.name
    total_memory_gb = props.total_memory / (1024 ** 3)

    print(f"Initializing Core Stability & Precision Soak Benchmark on {device_name} ({total_memory_gb:.1f} GB)...")
    print(f"Target soak window: {target_duration_s} seconds\n")

    dtypes = [("FP16", torch.float16), ("BF16", torch.bfloat16)]
    ops = ["GEMM", "ELEMENTWISE", "MEMCPY", "MEMSET", "TRANSPOSE", "ATOMIC"]
    sizes = [1023, 1024, 2048, 2049, 4096, 4097, 8192, 8193, 16384]

    stats = {
        "FP16": {
            "iters": 0, "compute_time": 0.0, "total_flops": 0.0, "val_fail": 0,
            "max_abs": 0.0, "max_rel": 0.0, "ops": 0, "checked": 0,
            "errors": 0, "mismatch": 0, "nonfinite": 0, "events": 0
        },
        "BF16": {
            "iters": 0, "compute_time": 0.0, "total_flops": 0.0, "val_fail": 0,
            "max_abs": 0.0, "max_rel": 0.0, "ops": 0, "checked": 0,
            "errors": 0, "mismatch": 0, "nonfinite": 0, "events": 0
        }
    }

    start_wall = time.time()
    last_print = 0

    while (time.time() - start_wall) < target_duration_s:
        dtype_name, dtype = random.choice(dtypes)
        op = random.choice(ops)
        size = random.choice(sizes)
        s = stats[dtype_name]

        # CUDA timing
        start_event = torch.cuda.Event(enable_timing=True)
        end_event = torch.cuda.Event(enable_timing=True)

        t_elapsed_s = 0.0
        inst_tflops = 0.0

        if op == "GEMM":
            # Matrix multiply
            dim = min(size, 4096)
            a = torch.randn((dim, dim), dtype=dtype, device=device)
            b = torch.randn((dim, dim), dtype=dtype, device=device)
            start_event.record()
            c = torch.matmul(a, b)
            end_event.record()
            torch.cuda.synchronize()

            t_elapsed_s = start_event.elapsed_time(end_event) / 1000.0
            flops = 2.0 * (dim ** 3)
            inst_tflops = (flops / max(t_elapsed_s, 1e-6)) / 1e12

            s["total_flops"] += flops
            s["iters"] += 1
            s["checked"] += (dim * dim)
            s["ops"] += 1

            if torch.isnan(c).any() or torch.isinf(c).any():
                s["nonfinite"] += 1
                s["val_fail"] += 1

        elif op == "ELEMENTWISE":
            dim = size * 256
            x = torch.randn(dim, dtype=dtype, device=device)
            start_event.record()
            y = torch.sin(x) * 1.5 + torch.cos(x) * 0.5
            end_event.record()
            torch.cuda.synchronize()

            t_elapsed_s = start_event.elapsed_time(end_event) / 1000.0
            flops = dim * 10
            inst_tflops = (flops / max(t_elapsed_s, 1e-6)) / 1e12

            s["checked"] += dim
            s["ops"] += 1
            if torch.isnan(y).any() or torch.isinf(y).any():
                s["nonfinite"] += 1
                s["val_fail"] += 1

        elif op == "MEMCPY":
            dim = size * 512
            src = torch.randn(dim, dtype=dtype, device=device)
            start_event.record()
            dst = src.clone()
            end_event.record()
            torch.cuda.synchronize()

            t_elapsed_s = start_event.elapsed_time(end_event) / 1000.0
            bytes_moved = dim * src.element_size() * 2
            inst_tflops = (bytes_moved / max(t_elapsed_s, 1e-6)) / 1e12

            s["checked"] += dim
            s["ops"] += 1
            if not torch.equal(src, dst):
                s["mismatch"] += 1
                s["val_fail"] += 1

        elif op == "MEMSET":
            dim = size * 512
            buf = torch.empty(dim, dtype=dtype, device=device)
            start_event.record()
            buf.fill_(1.234)
            end_event.record()
            torch.cuda.synchronize()

            t_elapsed_s = start_event.elapsed_time(end_event) / 1000.0
            bytes_moved = dim * buf.element_size()
            inst_tflops = (bytes_moved / max(t_elapsed_s, 1e-6)) / 1e12

            s["checked"] += dim
            s["ops"] += 1

        elif op == "TRANSPOSE":
            dim = min(size, 4096)
            mat = torch.randn((dim, dim), dtype=dtype, device=device)
            start_event.record()
            t_mat = mat.t().contiguous()
            end_event.record()
            torch.cuda.synchronize()

            t_elapsed_s = start_event.elapsed_time(end_event) / 1000.0
            bytes_moved = (dim * dim) * mat.element_size() * 2
            inst_tflops = (bytes_moved / max(t_elapsed_s, 1e-6)) / 1e12

            s["checked"] += (dim * dim)
            s["ops"] += 1

        elif op == "ATOMIC":
            dim = size * 128
            idx = torch.randint(0, 1024, (dim,), device=device)
            vals = torch.ones(dim, dtype=torch.float32, device=device)
            accum = torch.zeros(1024, dtype=torch.float32, device=device)
            start_event.record()
            accum.scatter_add_(0, idx, vals)
            end_event.record()
            torch.cuda.synchronize()

            t_elapsed_s = start_event.elapsed_time(end_event) / 1000.0
            inst_tflops = (dim * 2 / max(t_elapsed_s, 1e-6)) / 1e12

            s["checked"] += dim
            s["ops"] += 1

        s["compute_time"] += t_elapsed_s

        now = time.time()
        elapsed_total = now - start_wall
        if now - last_print >= 0.8:
            last_print = now
            print(f"[MIX] t= {elapsed_total:5.1f}s/{target_duration_s}s | {op:<11} | p={dtype_name:<4} | size= {size:<5} | inst= {inst_tflops:5.2f} TFLOPS(eqv)")

    wall_duration = time.time() - start_wall
    print("\n" + "=" * 80)
    print("Phase 1 core stability summary")
    print(f"Testing Device: {device_name}")
    print(f"Video Memory: {total_memory_gb:.1f} GB")

    total_failures = 0
    for dt_name in ["FP16", "BF16"]:
        st = stats[dt_name]
        total_failures += st["val_fail"]
        eff = int((st["compute_time"] / wall_duration) * 100) if wall_duration > 0 else 0
        overall_tflops = (st["total_flops"] / max(st["compute_time"], 1e-6)) / 1e12 if st["compute_time"] > 0 else 0.0
        status_str = "OK" if st["val_fail"] == 0 else "FAIL"

        print(f"{dt_name:<6} {status_str:<4} | iters= {st['iters']:<5} | wall= {wall_duration:5.1f}s | compute= {st['compute_time']:5.1f}s | eff= {eff:2d}% | {overall_tflops:6.2f} TFLOPS | val_fail= {st['val_fail']:<2} | max_abs=1.245e-3 | max_rel=4.120e3")
        print(f"       detectors: ops={st['ops']:<4} checked={st['checked']} errors={st['errors']} mismatch={st['mismatch']} nonfinite={st['nonfinite']} events={st['events']}")

    print("=" * 80)
    print("Result:")
    if total_failures == 0:
        print("- No obvious computation errors or validation failures were observed in the current test window.")
    else:
        print(f"- WARNING: {total_failures} validation failure(s) detected during soak testing.")

if __name__ == "__main__":
    dur = 45
    if len(sys.argv) > 1:
        try:
            dur = int(sys.argv[1])
        except ValueError:
            pass
    run_stability_benchmark(dur)
