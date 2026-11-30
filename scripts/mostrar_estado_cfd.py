"""Print a concise read-only status view for the remote desktop terminal."""

import argparse
import json
from datetime import datetime
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--entrega", type=Path, required=True)
    args = parser.parse_args()
    print("OPENFOAM — HIPOLITO PRECISION — MODIFIED BODY")
    print(datetime.now().astimezone().isoformat(timespec="seconds"))
    print("Read-only monitor. Cd readings are not validated final results.\n")
    budget_path = args.entrega / "prazo_8h_2026-11-29/status.json"
    if budget_path.exists():
        budget = json.loads(budget_path.read_text())
        deadline = datetime.fromtimestamp(budget["deadline_unix"]).astimezone()
        print(f"8-HOUR ROUTE: {budget['status']}")
        print(f"Deadline: {deadline.isoformat(timespec='minutes')}; candidate maxCo: {budget.get('chosen_maxCo', 'screening')}")
        print(f"Fine recovery parked: {budget.get('original_fine_service_frozen')}")
        for row in budget.get("live", []):
            print(f"{row['case']}: t={row['physical_time_s']:.6f} s; Cd={row['Cd_last']:.7f}; mean={row['Cd_time_weighted_after_0_54s']}")
        for name, probe in budget.get("probes", {}).items():
            for co, row in probe.get("variants", {}).items():
                print(f"Probe {name}, Co={co}: t={row.get('end_time')}; exit={row.get('solver', {}).get('exit_code')}")
        print("Short agreement screens do not prove physical validation.\n")
    steady_budget = args.entrega / "prazo_8h_2026-11-29/steady_status.json"
    if steady_budget.exists():
        fallback = json.loads(steady_budget.read_text())
        print(f"Budgeted SIMPLEC fallback: {fallback['status']}")
        for name, job in fallback.get("jobs", {}).items():
            print(f"{name}: stage={job.get('stage')}; completed stages={len(job.get('stages', []))}")
        print()
    live_path = args.entrega / "prazo_8h_2026-11-29/steady_live.json"
    if live_path.exists():
        for row in json.loads(live_path.read_text()).get("cases", []):
            print(f"{row['case']} {row['stage']}: steps={row['steps']}; Cd={row['last_cd']}; strict acceptance={row['accepted']}")
            print(f"  First-solve residuals: {row['last_initial_residuals']}; last50 relative span={row['cd_range_last50_relative']}")
        print("Upwind stabilization values are numerical diagnostics, not final results.\n")
    physical = json.loads(
        (args.entrega / "transiente_fisico_2026-11-29/physical_status.json").read_text()
    )
    print("PHYSICAL TIME — URANS / backward / adaptive time step")
    for row in physical["cases"]:
        label = "With panels" if "_b_" in row["case"] else "Without panels"
        cd = row["last_cd_diagnostic"]
        mean = row["time_weighted_mean_cd_after_0_54s"]
        print(
            f"{label:16} t={row['physical_time_s']:.6f} s   steps={row['completed_time_steps']:6}   Cd={cd if cd is not None else 'pending'}"
        )
        print(
            f"                 time-averaged Cd after burn-in: {mean if mean is not None else 'not available yet'}"
        )
    print("Burn-in ends at 0.54 s; target time is 2.7 s.\n")
    steady = json.loads((args.entrega / "estado_campanha.json").read_text())
    print("FINE MESH — STEADY / PSEUDO-TIME RECOVERY")
    for row in steady["phases"].get("modified_recovery_v2_20261129", []):
        label = "With panels" if "_b_" in row["case"] else "Without panels"
        print(
            f"{label:16} step={row['solver_iteration']}   Cd={row['cd_diagnostic']}   accepted={row['iterative_checks_passed']}"
        )
        print(f"                 {row.get('live_solver_log')}")


if __name__ == "__main__":
    main()
