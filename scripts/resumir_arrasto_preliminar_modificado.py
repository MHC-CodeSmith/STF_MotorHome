"""Snapshot iteration-averaged drag without claiming steady convergence."""

import argparse
import csv
import hashlib
import json
import re
import time
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--casos", type=Path, required=True)
    parser.add_argument("--destino", type=Path, required=True)
    args = parser.parse_args()
    args.destino.mkdir(parents=True, exist_ok=True)
    rows = []
    for case in sorted(args.casos.glob("02_modificado_*")):
        path = case / "log.steady_verification"
        raw = path.read_bytes()
        text = raw.decode(errors="replace")
        samples = []
        for block in re.split(r"^Time = ", text, flags=re.MULTILINE)[1:]:
            match = re.search(r"^\s*Cd:\s+(\S+)", block, re.MULTILINE)
            if match:
                samples.append((float(block.splitlines()[0]), float(match[1])))
        if len(samples) < 500:
            raise RuntimeError("Need at least 500 high-order steady drag samples")
        values = [value for _, value in samples[-500:]]
        mean = sum(values) / 500
        spec = json.loads((case / "entrada_comparacao.json").read_text())
        area = spec["area_referencia_m2"]
        velocity = spec["velocity_m_s"]
        rows.append(
            {
                "case": case.name,
                "panels": spec["panel_present"],
                "first_iteration": samples[-500][0],
                "last_iteration": samples[-1][0],
                "cd_iteration_mean_500": mean,
                "cd_iteration_min_500": min(values),
                "cd_iteration_max_500": max(values),
                "half_window_mean_change_percent": 100
                * (sum(values[250:]) / sum(values[:250]) - 1),
                "area_ref_m2": area,
                "cda_iteration_mean_m2": mean * area,
                "drag_iteration_mean_n": 0.5 * 1.1 * velocity**2 * mean * area,
                "solver_end_marker": bool(re.search(r"^End\s*$", text, re.MULTILINE)),
                "steady_solver_converged": "SIMPLE solution converged" in text,
                "source_log": str(path),
                "source_snapshot_sha256": hashlib.sha256(raw).hexdigest(),
                "source_snapshot_bytes": len(raw),
            }
        )
    if len(rows) != 2 or {r["panels"] for r in rows} != {False, True}:
        raise RuntimeError("Expected both modified-body solar conditions")
    result = {
        "snapshot_unix": time.time(),
        "status": "PRELIMINARY_SIMULATED_DRAG_NOT_CONVERGED",
        "acceptance_criteria_changed": False,
        "physical_validation": False,
        "grid_independence": False,
        "iteration_range_is_confidence_interval": False,
        "iteration_average_is_physical_time_average": False,
        "purpose": "Report actual drag magnitudes and iteration variability; do not tune Cd or relabel failed residual checks",
        "cases": rows,
    }
    (args.destino / "arrasto_preliminar.json").write_text(
        json.dumps(result, indent=2) + "\n"
    )
    with (args.destino / "arrasto_preliminar.csv").open("w") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
