"""Save live campaign status and evidence of the actual CFD GPU processes."""

import argparse
import json
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path


def tail(path, limit=200000):
    if not path.exists():
        return ""
    with path.open("rb") as stream:
        stream.seek(max(0, path.stat().st_size - limit))
        return stream.read().decode(errors="replace")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--destino", type=Path, required=True)
    parser.add_argument("--intervalo", type=int, default=30)
    parser.add_argument("--publicar-fases-finalizadas", action="store_true")
    parser.add_argument(
        "--phases",
        nargs="+",
        default=[
            "precision_v1_quality",
            "precision_v2_quality",
            "precision_v1",
            "precision_v1_recovery",
            "precision_v2_refined",
            "precision_v2_refined_recovery",
            "stability_diagnostic",
        ],
    )
    parser.add_argument(
        "--current-phases",
        nargs="+",
        default=["precision_v1_quality", "precision_v2_quality"],
    )
    parser.add_argument(
        "--units",
        nargs="+",
        default=[
            "stf-aero-gpu-campaign-20261127",
            "stf-aero-quality-campaign-20261127",
            "stf-aero-quality-mesh-v1-20261127",
            "stf-aero-quality-mesh-v2-probe-20261127",
            "stf-aero-recovery-campaign-20261127",
            "stf-aero-stability-diagnostic-20261127",
            "stf-aero-recovery-original-panels-20261127",
            "stf-aero-refined-meshes-20261127",
        ],
    )
    args = parser.parse_args()
    args.destino.mkdir(parents=True, exist_ok=True)
    published = {}
    compared = False
    while True:
        now = datetime.now(timezone.utc).isoformat()
        state = {
            "updated_utc": now,
            "validated_cd": None,
            "current_phases": args.current_phases,
            "phase_scope": {
                phase: "current" if phase in args.current_phases else "superseded"
                for phase in args.phases
            },
            "current_campaign_summary": {},
            "phases": {},
        }
        for phase in args.phases:
            cases = []
            if not (args.cache / phase).exists():
                continue
            for case in sorted((args.cache / phase).iterdir()):
                if not (case / "entrada_comparacao.json").exists():
                    continue
                row = {"case": case.name, "mesh_verified": False}
                row["mesh_verified"] = (case / "reuse_verified_mesh.json").exists()
                for filename in ["resultado_malha.json", "resultado_execucao.json"]:
                    try:
                        row[filename] = json.loads((case / filename).read_text())
                    except (FileNotFoundError, json.JSONDecodeError):
                        pass
                live_logs = [
                    case / name
                    for name in [
                        "log.simpleFoam",
                        "log.standard_simple",
                        "log.pseudo_transient_lts",
                        "log.steady_verification",
                    ]
                    if (case / name).exists()
                ]
                live_log = (
                    max(live_logs, key=lambda path: path.stat().st_mtime).name
                    if live_logs
                    else "log.simpleFoam"
                )
                row["live_solver_log"] = live_log
                row["pseudo_time_not_physical"] = live_log == "log.pseudo_transient_lts"
                for logfile, pattern, key in [
                    (
                        "log.snappyHexMesh",
                        r"Layer addition iteration (\d+)",
                        "layer_iteration",
                    ),
                    (live_log, r"^Time = ([0-9.eE+-]+)", "solver_iteration"),
                ]:
                    values = re.findall(pattern, tail(case / logfile), re.MULTILINE)
                    row[key] = float(values[-1]) if values else None
                solver_text = tail(case / live_log, 500000)
                cds = [
                    float(v)
                    for v in re.findall(r"^\s*Cd:\s+(\S+)", solver_text, re.MULTILINE)
                ]
                row["cd_diagnostic"] = cds[-1] if cds else None
                row["solver_converged"] = "SIMPLE solution converged" in solver_text
                row["solver_end"] = bool(
                    re.search(r"^End\s*$", solver_text, re.MULTILINE)
                )
                row["cd_span_last50"] = (
                    (max(cds[-50:]) - min(cds[-50:]))
                    / max(abs(sum(cds[-50:]) / 50), 1e-12)
                    if len(cds) >= 50
                    else None
                )
                execution = row.get("resultado_execucao.json", {})
                row["iterative_checks_passed"] = bool(
                    row["solver_converged"]
                    and row["solver_end"]
                    and row["cd_span_last50"] is not None
                    and row["cd_span_last50"] < 0.01
                    and execution.get("mesh_ok")
                    and execution.get("simpleFoam", {}).get("exit_code") == 0
                )
                cases.append(row)
            state["phases"][phase] = cases
        current_cases = [
            row
            for phase in args.current_phases
            for row in state["phases"].get(phase, [])
        ]
        state["current_campaign_summary"] = {
            "total_cases": len(current_cases),
            "meshes_verified": sum(row["mesh_verified"] for row in current_cases),
            "solver_runs_with_end_marker": sum(
                row["solver_end"] for row in current_cases
            ),
            "solver_runs_accepted": sum(
                row["iterative_checks_passed"] for row in current_cases
            ),
            "diagnostic_cd_values_are_final_results": False,
        }
        sample = subprocess.run(
            [
                "nvidia-smi",
                "--query-compute-apps=pid,gpu_uuid,used_memory",
                "--format=csv,noheader,nounits",
            ],
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
        observed = []
        for line in sample.stdout.splitlines():
            pid = line.split(",", 1)[0].strip()
            try:
                command = (
                    Path(f"/proc/{pid}/cmdline")
                    .read_bytes()
                    .replace(b"\0", b" ")
                    .decode()
                )
            except (OSError, UnicodeError):
                continue
            if (
                "simpleFoam" in command
                and str(args.cache) in command
                and any(f"/{phase}/" in command for phase in args.phases)
            ):
                observed.append({"sample": line, "command": command})
        state["gpu_processes"] = observed
        if observed:
            with (args.destino / "gpu_process_observations.jsonl").open("a") as stream:
                stream.write(json.dumps({"utc": now, "processes": observed}) + "\n")
        services = {}
        for name in args.units:
            unit = subprocess.run(
                [
                    "systemctl",
                    "--user",
                    "show",
                    name,
                    "--property=ActiveState",
                    "--value",
                ],
                capture_output=True,
                text=True,
                timeout=15,
                check=False,
            )
            services[name] = unit.stdout.strip()
        state["services"] = services
        state["campaign_service"] = (
            "active"
            if any(value in ["active", "activating"] for value in services.values())
            else "inactive"
        )
        if args.publicar_fases_finalizadas:
            for phase in args.current_phases:
                rows = state["phases"].get(phase, [])
                valid_scope = len(rows) == 6 or (
                    len(rows) == 2
                    and all(row["case"].startswith("02_modificado_") for row in rows)
                )
                finished = valid_scope and all(
                    row.get("resultado_execucao.json", {}).get("finished_unix")
                    for row in rows
                )
                if phase not in published and (
                    finished or state["campaign_service"] == "inactive"
                ):
                    destination = args.destino / "resultados_disponiveis" / phase
                    destination.mkdir(parents=True, exist_ok=True)
                    with (destination / "collection.log").open("a") as stream:
                        process = subprocess.run(
                            [
                                sys.executable,
                                str(
                                    Path(__file__).with_name(
                                        "coletar_comparacao_carrocerias.py"
                                    )
                                ),
                                "--casos",
                                str(args.cache / phase),
                                "--destino",
                                str(destination),
                            ],
                            stdout=stream,
                            stderr=subprocess.STDOUT,
                            check=False,
                        )
                    if process.returncode == 0:
                        published[phase] = str(destination)
        state["published_phase_collections"] = published
        if args.publicar_fases_finalizadas and len(published) == 2 and not compared:
            summaries = [
                Path(published[phase]) / "resumo.json" for phase in args.current_phases
            ]
            data = [json.loads(path.read_text()) for path in summaries]
            modified_pair = all(
                summary.get("scope") == "modified_pair" for summary in data
            )
            if all(
                summary.get("complete_six_cases")
                or (modified_pair and all(row["completed"] for row in summary["cases"]))
                for summary in data
            ):
                destination = args.destino / "resultados_disponiveis"
                with (destination / "grid_comparison.log").open("a") as stream:
                    process = subprocess.run(
                        [
                            sys.executable,
                            str(
                                Path(__file__).with_name("comparar_refinamentos_cfd.py")
                            ),
                            "--inicial",
                            str(summaries[0]),
                            "--refinada",
                            str(summaries[1]),
                            "--destino",
                            str(destination),
                            *(["--modified-pair"] if modified_pair else []),
                        ],
                        stdout=stream,
                        stderr=subprocess.STDOUT,
                        check=False,
                    )
                compared = process.returncode == 0
        state["two_grid_comparison_written"] = compared
        pending = args.destino / "estado_campanha.tmp"
        pending.write_text(json.dumps(state, indent=2) + "\n")
        pending.replace(args.destino / "estado_campanha.json")
        if state["campaign_service"] != "active":
            break
        time.sleep(args.intervalo)


if __name__ == "__main__":
    main()
