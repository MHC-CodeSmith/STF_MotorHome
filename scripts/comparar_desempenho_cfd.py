"""Compare a bounded CPU run with matching GPU iterations; retain timing caveats."""

import argparse
import json
import re
import time
from pathlib import Path


def samples(path):
    result = {}
    text = path.read_text(errors="replace") if path.exists() else ""
    for block in re.split(r"^Time = ", text, flags=re.MULTILINE)[1:]:
        iteration = float(block.splitlines()[0])
        clock = re.search(r"ClockTime = (\S+) s", block)
        cd = re.search(r"^\s*Cd:\s+(\S+)", block, re.MULTILINE)
        if clock and cd:
            result[iteration] = {"clock_s": float(clock[1]), "cd": float(cd[1])}
    return result, bool(re.search(r"^End\s*$", text, re.MULTILINE))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cpu-log", type=Path, required=True)
    parser.add_argument("--gpu-log", type=Path, required=True)
    parser.add_argument("--destino", type=Path, required=True)
    parser.add_argument("--wait-seconds", type=int, default=1800)
    args = parser.parse_args()
    start = time.monotonic()
    while True:
        cpu, cpu_finished = samples(args.cpu_log)
        gpu, _ = samples(args.gpu_log)
        common = sorted(set(cpu) & set(gpu))
        if cpu_finished and len(common) >= 20:
            break
        if time.monotonic() - start > args.wait_seconds:
            raise TimeoutError("No completed 20-iteration CPU comparison")
        time.sleep(15)
    selected = common[:20]
    first, last = selected[0], selected[-1]
    cpu_elapsed = cpu[last]["clock_s"] - cpu[first]["clock_s"]
    gpu_elapsed = gpu[last]["clock_s"] - gpu[first]["clock_s"]
    max_cd_difference = max(abs(cpu[i]["cd"] / gpu[i]["cd"] - 1) for i in selected)
    result = {
        "collected_unix": time.time(),
        "cpu_log": str(args.cpu_log),
        "gpu_log": str(args.gpu_log),
        "cpu_backend": "native OpenFOAM, MPI4",
        "gpu_backend": "OGL CUDA, MPI2",
        "matched_iterations": selected,
        "cpu_interval_s": cpu_elapsed,
        "gpu_interval_s": gpu_elapsed,
        "observed_cpu_speed_factor_vs_gpu": gpu_elapsed / cpu_elapsed,
        "max_relative_cd_difference": max_cd_difference,
        "short_run_cd_agreement_below_half_percent": max_cd_difference < 0.005,
        "linear_absolute_tolerance_both": 1e-9,
        "linear_relative_tolerance_both": 0.001,
        "shared_host_load_confounds_timing": True,
        "steady_state_speedup_proven": False,
        "physical_validation": False,
        "production_backend_changed": False,
    }
    args.destino.mkdir(parents=True, exist_ok=True)
    (args.destino / "comparacao_desempenho.json").write_text(
        json.dumps(result, indent=2) + "\n"
    )
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
