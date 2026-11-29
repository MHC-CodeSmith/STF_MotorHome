"""Save physical-time drag statistics separately from steady iteration averages."""

import argparse
import csv
import json
import re
import subprocess
import time
from itertools import pairwise
from pathlib import Path


def mean_interval(samples, lower, upper):
    integral = 0.0
    duration = 0.0
    for (ta, va), (tb, vb) in pairwise(samples):
        a, b = max(ta, lower), min(tb, upper)
        if b <= a or tb <= ta:
            continue
        left = va + (vb - va) * (a - ta) / (tb - ta)
        right = va + (vb - va) * (b - ta) / (tb - ta)
        integral += 0.5 * (left + right) * (b - a)
        duration += b - a
    return integral / duration if duration > 0 else None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--casos", type=Path, required=True)
    parser.add_argument("--destino", type=Path, required=True)
    args = parser.parse_args()
    args.destino.mkdir(parents=True, exist_ok=True)
    while True:
        rows = []
        for case in sorted(args.casos.glob("02_modificado_*")):
            log = case / "log.pimpleFoam"
            text = log.read_text(errors="replace") if log.exists() else ""
            samples = []
            for block in re.split(r"^Time = ", text, flags=re.MULTILINE)[1:]:
                match = re.search(r"^\s*Cd:\s+(\S+)", block, re.MULTILINE)
                if match:
                    samples.append((float(block.splitlines()[0]), float(match[1])))
            end = samples[-1][0] if samples else 0
            blocks = (
                [
                    mean_interval(samples, 0.54 + i * 0.54, 1.08 + i * 0.54)
                    for i in range(4)
                ]
                if end >= 2.7 - 1e-8
                else []
            )
            drift = (
                (max(blocks) - min(blocks)) / abs(sum(blocks) / 4)
                if blocks and all(v is not None for v in blocks)
                else None
            )
            clocks = [float(v) for v in re.findall(r"ClockTime = (\S+) s", text)]
            row = {
                "case": case.name,
                "physical_time_s": end,
                "completed_time_steps": len(samples),
                "last_cd_diagnostic": samples[-1][1] if samples else None,
                "time_weighted_mean_cd_after_0_54s": mean_interval(samples, 0.54, end),
                "statistical_window_complete": end >= 2.7 - 1e-8,
                "block_means_cd": blocks,
                "block_mean_relative_span": drift,
                "mean_stability_screen_passed": drift is not None and drift < 0.01,
                "physical_validation": False,
                "grid_independence": False,
                "time_step_sensitivity_demonstrated": False,
                "steady_convergence_claimed": False,
                "solver_end_marker": bool(re.search(r"^End\s*$", text, re.MULTILINE)),
                "fatal_error": "FOAM FATAL" in text,
                "clock_s": clocks[-1] if clocks else None,
            }
            rows.append(row)
            with (args.destino / (case.name + "_physical_history.csv")).open(
                "w"
            ) as stream:
                writer = csv.writer(stream, lineterminator="\n")
                writer.writerow(["physical_time_s", "Cd"])
                writer.writerows(samples)
        active = subprocess.run(
            [
                "systemctl",
                "--user",
                "is-active",
                "stf-aero-physical-time-20261129.service",
            ],
            capture_output=True,
            text=True,
            check=False,
        ).stdout.strip()
        result = {
            "updated_unix": time.time(),
            "service": active,
            "method": "physical-time URANS, backward/PIMPLE, native pressure + CUDA momentum/turbulence",
            "burn_in_s": 0.54,
            "end_target_s": 2.7,
            "cases": rows,
        }
        pending = args.destino / "physical_status.tmp"
        pending.write_text(json.dumps(result, indent=2) + "\n")
        pending.replace(args.destino / "physical_status.json")
        if active not in ["active", "activating"]:
            break
        time.sleep(30)


if __name__ == "__main__":
    main()
