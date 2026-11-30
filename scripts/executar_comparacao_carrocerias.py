"""Run matched cases with bounded workers/MPI; retain failures and raw logs."""

import argparse
import fcntl
import hashlib
import json
import os
import re
import shutil
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from queue import SimpleQueue
from threading import local

from executar_openfoam import ambiente
from processo_cfd_monitorado import run as run_monitored


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--casos", type=Path, required=True)
    p.add_argument("--prefixo", type=Path, required=True)
    p.add_argument("--workers", type=int, default=1)
    p.add_argument("--mpi", type=int, default=1)
    p.add_argument("--gpu-lib", type=Path)
    p.add_argument("--devices", type=int, nargs="+")
    p.add_argument("--inicio", type=int, default=0)
    p.add_argument("--fim", type=int)
    p.add_argument("--potential", action="store_true")
    p.add_argument("--resume-latest", action="store_true")
    p.add_argument("--aguardar-malha", action="store_true")
    p.add_argument("--timeout-s", type=int, default=21600)
    a = p.parse_args()
    env = ambiente(a.prefixo)
    # Separate mpirun jobs otherwise bind their first two ranks to the same cores.
    env["OMPI_MCA_hwloc_base_binding_policy"] = "none"
    if a.gpu_lib:
        if a.mpi < 2:
            raise ValueError(
                "This OGL release requires an MPI communicator: use --mpi 2"
            )
        if not (a.gpu_lib / "libOGL.so").is_file():
            raise FileNotFoundError(a.gpu_lib / "libOGL.so")
        env["LD_LIBRARY_PATH"] = os.pathsep.join(
            [str(a.gpu_lib), "/usr/local/cuda/lib64", env["LD_LIBRARY_PATH"]]
        )
    if not 1 <= a.workers <= 2 or not 1 <= a.mpi <= 4:
        raise ValueError("Supported limits: workers 1–2; MPI 1–4")
    worker_state = local()
    devices = SimpleQueue()
    selected_devices = a.devices if a.devices is not None else list(range(a.workers))
    if len(selected_devices) != a.workers or len(set(selected_devices)) != a.workers:
        raise ValueError("Provide one distinct device per worker")
    for device in selected_devices:
        devices.put(device)

    def init_worker():
        worker_state.device = devices.get()

    def run_case(case):
        wait_start = time.monotonic()
        while a.aguardar_malha and not (case / "reuse_verified_mesh.json").exists():
            mesh_status = case / "resultado_malha.json"
            if mesh_status.exists():
                try:
                    passed = json.loads(mesh_status.read_text()).get(
                        "last_stage_passed", True
                    )
                except json.JSONDecodeError:
                    passed = True
                if not passed:
                    raise RuntimeError(f"Mesh generation failed: {case}")
            if time.monotonic() - wait_start > a.timeout_s:
                raise TimeoutError(f"Waiting for verified mesh: {case}")
            time.sleep(15)
        case_env = env.copy()
        mpi_tmp = case.resolve() / ".mpi-tmp"
        mpi_tmp.mkdir(exist_ok=True)
        case_env["OMPI_MCA_orte_tmpdir_base"] = str(mpi_tmp)
        if a.gpu_lib:
            case_env["CUDA_VISIBLE_DEVICES"] = str(worker_state.device)
            from configurar_backend_gpu import configure

            configure(case)
        result = {"case": case.name, "started_unix": time.time(), "validated_cd": None}
        result["backend"] = "OGL CUDA" if a.gpu_lib else "OpenFOAM CPU"
        result["mpi_binding_policy"] = "none; OS scheduling within campaign CPU quota"
        result["cuda_visible_devices"] = case_env.get("CUDA_VISIBLE_DEVICES")
        stages = [
            ("blockMesh", []),
            ("snappyHexMesh", ["-overwrite"]),
            ("checkMesh", []),
        ]
        if (case / "reuse_verified_mesh.json").exists():
            if not (case / "constant/polyMesh/faces").exists():
                raise RuntimeError("Requested reuse without saved mesh")
            result["reused_mesh"] = json.loads(
                (case / "reuse_verified_mesh.json").read_text()
            )
            for name, digest in result["reused_mesh"]["mesh_sha256"].items():
                if (
                    hashlib.sha256(
                        (case / "constant/polyMesh" / name).read_bytes()
                    ).hexdigest()
                    != digest
                ):
                    raise RuntimeError("Saved mesh changed after verification")
            if (
                "reached limit"
                in (case / "log.snappyHexMesh").read_text(errors="replace").lower()
            ):
                raise RuntimeError("Refinement cap reached in saved mesh")
            stages = [("checkMesh", [])]
        elif (case / "resume_snapped.json").exists():
            if not (case / "constant/polyMesh/faces").exists():
                raise RuntimeError("Requested layer resume without saved mesh")
            result["resume_snapped"] = json.loads(
                (case / "resume_snapped.json").read_text()
            )
            stages = [("checkMesh_snapped", []), *stages[1:]]
        spec = json.loads((case / "entrada_comparacao.json").read_text())
        resume = a.resume_latest
        if resume:
            common_times = None
            processors = sorted(case.glob("processor[0-9]*"))
            if len(processors) != a.mpi:
                raise RuntimeError("Resume requires the original MPI decomposition")
            for processor in processors:
                complete = set()
                for directory in processor.iterdir():
                    try:
                        value = float(directory.name)
                    except ValueError:
                        continue
                    if value > 0 and all(
                        (directory / name).is_file()
                        for name in ["U", "p", "k", "omega", "nut"]
                    ):
                        complete.add(value)
                common_times = (
                    complete if common_times is None else common_times & complete
                )
            if not common_times:
                raise RuntimeError("No complete common checkpoint for resume")
            latest = max(common_times)
            if any(
                max(
                    float(d.name)
                    for d in processor.iterdir()
                    if d.is_dir() and re.fullmatch(r"[0-9.eE+-]+", d.name)
                )
                != latest
                for processor in processors
            ):
                raise RuntimeError("Processor latest times do not match")
            control = case / "system/controlDict"
            control.write_text(
                re.sub(
                    r"startFrom\s+\w+;", "startFrom latestTime;", control.read_text()
                )
            )
            result["resumed_from_iteration"] = latest
        warm_source = spec.get("warm_start_source_case")
        if warm_source and not resume:
            source = Path(warm_source).resolve()
            previous_path = source / "resultado_execucao.json"
            previous = json.loads(previous_path.read_text())
            source_spec = json.loads((source / "entrada_comparacao.json").read_text())
            if not (
                previous.get("mesh_ok")
                and previous.get("solver_converged")
                and previous.get("simpleFoam", {}).get("exit_code") == 0
                and previous.get("cd_span_last50", float("inf")) < 0.01
                and source_spec["superficie_sha256"] == spec["superficie_sha256"]
                and source_spec["panel_present"] == spec["panel_present"]
                and source_spec["area_referencia_m2"] == spec["area_referencia_m2"]
                and source_spec["velocity_m_s"] == spec["velocity_m_s"]
            ):
                raise RuntimeError(
                    f"Warm start requires an accepted matching source: {source}"
                )
            fields = ["U", "p", "k", "omega", "nut"]
            common_times = None
            for processor in sorted(source.glob("processor[0-9]*")):
                complete = set()
                for directory in processor.iterdir():
                    try:
                        value = float(directory.name)
                    except ValueError:
                        continue
                    if value > 0 and all(
                        (directory / name).exists() for name in fields
                    ):
                        complete.add(value)
                common_times = (
                    complete if common_times is None else common_times & complete
                )
            if not common_times:
                raise RuntimeError(f"No complete decomposed source fields: {source}")
            source_time = max(common_times)
            (case / "0_before_mapping").mkdir()
            for name in fields:
                shutil.copy2(case / "0" / name, case / "0_before_mapping" / name)
            mapping = {
                "source_case": str(source),
                "source_time": source_time,
                "source_result_sha256": hashlib.sha256(
                    previous_path.read_bytes()
                ).hexdigest(),
                "method": "mapFields interpolate, consistent geometry, decomposed source",
                "purpose": "Initial field continuation only; fine-grid acceptance remains independent",
            }
            (case / "warm_start_protocol.json").write_text(
                json.dumps(mapping, indent=2) + "\n"
            )
            result["warm_start"] = mapping
            stages.append(
                (
                    "mapFields",
                    [
                        str(source),
                        "-parallelSource",
                        "-sourceTime",
                        f"{source_time:g}",
                        "-consistent",
                        "-mapMethod",
                        "interpolate",
                    ],
                )
            )
        elif a.potential and not resume:
            stages.append(("potentialFoam", ["-initialiseUBCs"]))
        if a.mpi > 1 and not resume:
            (case / "system/decomposeParDict").write_text(
                "FoamFile {version 2.0; format ascii; class dictionary; object decomposeParDict;}\n"
                f"numberOfSubdomains {a.mpi}; method simple; simpleCoeffs {{n ({a.mpi} 1 1); delta 0.001;}}\n"
                "distributed no; roots ();\n"
            )
            stages.append(("decomposePar", []))
        stages.append(("simpleFoam", []))
        for tool, args in stages:
            binary = "checkMesh" if tool == "checkMesh_snapped" else tool
            if binary == "checkMesh" and (case / "system/meshQualityDict").exists():
                args = [*args, "-meshQuality"]
            command = [binary, "-case", str(case.resolve()), *args]
            if tool == "simpleFoam" and a.mpi > 1:
                command = ["mpirun", "-np", str(a.mpi), *command, "-parallel"]
            log = case / ("log." + tool)
            if log.exists():
                raise FileExistsError(log)
            start = time.time()
            if tool == "mapFields":
                with (case.parent.parent / ".stf-field-mapping.lock").open("a") as lock:
                    fcntl.flock(lock, fcntl.LOCK_EX)
                    stage_result = run_monitored(command, case_env, log, a.timeout_s)
            else:
                stage_result = run_monitored(
                    command, case_env, log, a.timeout_s, guard=tool == "simpleFoam"
                )
            code = stage_result["exit_code"]
            text = log.read_text(errors="replace")
            result[tool] = {**stage_result, "elapsed_s": time.time() - start}
            if tool.startswith("checkMesh"):
                result["mesh_ok"] = "Mesh OK." in text
                m = re.search(r"cells:\s+(\d+)", text)
                result["cells"] = int(m[1]) if m else None
            if tool == "snappyHexMesh":
                result["refinement_truncated"] = "reached limit" in text.lower()
            if tool == "simpleFoam":
                result["solver_converged"] = "SIMPLE solution converged" in text
                cd = [float(x) for x in re.findall(r"Cd:\s+([\deE.+-]+)", text)]
                result["last_cd_diagnostic"] = cd[-1] if cd else None
                if len(cd) >= 50:
                    tail = cd[-50:]
                    result["cd_span_last50"] = (max(tail) - min(tail)) / max(
                        abs(sum(tail) / len(tail)), 1e-12
                    )
                cfg = json.loads((case / "entrada_comparacao.json").read_text())
                area = cfg["area_referencia_m2"]
                result["area_m2"] = area
                result["cda_m2"] = cd[-1] * area if cd else None
                result["drag_n"] = (
                    0.5 * 1.1 * 22.222222**2 * result["cda_m2"] if cd else None
                )
                with (case / "log.yPlus").open("x") as stream:
                    ycommand = [
                        "simpleFoam",
                        "-case",
                        str(case.resolve()),
                        "-postProcess",
                        "-func",
                        "yPlus",
                        "-latestTime",
                    ]
                    if a.mpi > 1:
                        ycommand = ["mpirun", "-np", str(a.mpi), *ycommand, "-parallel"]
                    yproc = subprocess.run(
                        ycommand,
                        env=case_env,
                        stdout=stream,
                        stderr=subprocess.STDOUT,
                        timeout=120,
                        check=False,
                    )
                result["yplus_exit_code"] = yproc.returncode
                y = (case / "log.yPlus").read_text(errors="replace")
                result["yplus"] = {
                    r[0]: [float(v) for v in r[1:]]
                    for r in re.findall(
                        r"patch (\w+) y\+ : min = ([\deE.+-]+), max = ([\deE.+-]+), average = ([\deE.+-]+)",
                        y,
                    )
                }
            (case / "resultado_execucao.json").write_text(
                json.dumps(result, indent=2) + "\n"
            )
            print(
                json.dumps({"case": case.name, "tool": tool, **result[tool]}),
                flush=True,
            )
            if (
                code
                or (tool.startswith("checkMesh") and not result["mesh_ok"])
                or result.get("refinement_truncated")
            ):
                break
        result["finished_unix"] = time.time()
        (case / "resultado_execucao.json").write_text(
            json.dumps(result, indent=2) + "\n"
        )
        return result

    cases = [
        c for c in sorted(a.casos.iterdir()) if (c / "entrada_comparacao.json").exists()
    ][a.inicio : a.fim]
    with ThreadPoolExecutor(max_workers=a.workers, initializer=init_worker) as pool:
        results = list(pool.map(run_case, cases))
    if any(
        r.get("simpleFoam", {}).get("exit_code") != 0
        or not r.get("solver_converged")
        or r.get("cd_span_last50", float("inf")) >= 0.01
        for r in results
    ):
        raise SystemExit(
            "One or more cases failed acceptance checks; inspect retained logs"
        )


if __name__ == "__main__":
    main()
