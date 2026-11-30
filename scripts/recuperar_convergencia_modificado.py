"""Recover the selected modified-body pair without relaxing acceptance criteria.

Standard SIMPLE and pseudo-transient LTS are numerical continuation methods.
Only a subsequent high-order steady solve can satisfy the existing acceptance
criteria. Local pseudo-time is never presented as physical elapsed time.
"""

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from executar_openfoam import ambiente
from processo_cfd_monitorado import run


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--destino", type=Path, required=True)
    args = parser.parse_args()
    cache = args.cache.resolve()
    repo = Path(__file__).resolve().parents[1]
    args.destino.mkdir(parents=True, exist_ok=True)
    lock = threading.Lock()
    state = {"started_unix": time.time(), "status": "running", "jobs": {}}
    prefix = cache / "software/openfoam2412"
    phases = ["modified_recovery_v1_20261129", "modified_recovery_v2_20261129"]
    env = ambiente(prefix)
    env["LD_LIBRARY_PATH"] = os.pathsep.join(
        [
            str(cache / "software/ogl-install/lib"),
            "/usr/local/cuda/lib64",
            env["LD_LIBRARY_PATH"],
        ]
    )
    env["OMPI_MCA_hwloc_base_binding_policy"] = "none"

    def publish(case, **values):
        with lock:
            state["jobs"].setdefault(str(case), {}).update(values)
            state["updated_unix"] = time.time()
            pending = args.destino / "scheduler.tmp"
            pending.write_text(json.dumps(state, indent=2) + "\n")
            pending.replace(args.destino / "scheduler.json")
        print(json.dumps({"case": str(case), **values}), flush=True)

    def copyfile(source, target):
        subprocess.run(
            [
                "cp",
                "--reflink=auto",
                "--preserve=mode,timestamps",
                str(source),
                str(target),
            ],
            check=True,
        )
        return str(target)

    def latest(case):
        complete = []
        for processor in sorted(case.glob("processor[0-9]*")):
            found = set()
            for directory in processor.iterdir():
                try:
                    value = float(directory.name)
                except ValueError:
                    continue
                if all(
                    (directory / name).is_file()
                    for name in ["U", "p", "k", "omega", "nut"]
                ):
                    found.add(value)
            complete.append(found)
        if len(complete) != 2 or not set.intersection(*complete):
            raise RuntimeError("Missing common complete two-rank checkpoint")
        checkpoint = max(set.intersection(*complete))
        if any(max(times) != checkpoint for times in complete):
            raise RuntimeError("Inconsistent processor checkpoints")
        return checkpoint

    prepared = [[], []]
    for level, source_phase in enumerate(
        ["precision_parallel_v1_20261128", "precision_parallel_v2_20261128"]
    ):
        root = cache / phases[level]
        root.mkdir(exist_ok=False)
        for device, source in enumerate(
            sorted((cache / source_phase).glob("02_modificado_*"))
        ):
            case = root / source.name
            shutil.copytree(
                source,
                case,
                copy_function=copyfile,
                ignore=shutil.ignore_patterns(
                    ".mpi-tmp", "postProcessing", "previous_attempt"
                ),
            )
            archive = case / "previous_attempt"
            archive.mkdir()
            for path in (
                list(case.glob("log.*"))
                + list(case.glob("parallel_*.log"))
                + [case / "resultado_execucao.json"]
            ):
                if path.exists():
                    path.rename(archive / path.name)
            # Keep mesh generator evidence in its canonical location for collectors.
            for name in ["log.snappyHexMesh", "log.checkMesh_prepared"]:
                if (archive / name).exists():
                    shutil.copy2(archive / name, case / name)
            original = case / "system_before_recovery"
            shutil.copytree(case / "system", original)
            spec_path = case / "entrada_comparacao.json"
            spec = json.loads(spec_path.read_text())
            spec.pop("warm_start_source_case", None)
            spec.update(
                {
                    "recovery_revision": "modified-only-20261129",
                    "previous_case": str(source),
                    "initialization": "Unaccepted coarse fields at 6000 used only as initial guess"
                    if level == 0
                    else "Independent fine initial fields",
                    "pressure_velocity_coupling": "standard SIMPLE; conditional PIMPLE localEuler continuation; steady verification",
                    "pressure_relaxation": 0.3,
                    "U_k_omega_relaxation": 0.7,
                    "validated_cd": None,
                    "physical_validation": False,
                }
            )
            spec_path.write_text(json.dumps(spec, indent=2) + "\n")
            prepared[device].append((level, case))
            publish(case, status="prepared", device=device, mesh_level=level)

    def solve(device):
        case_env = env.copy()
        case_env["CUDA_VISIBLE_DEVICES"] = str(device)
        for level, case in prepared[device]:
            result = {
                "case": case.name,
                "started_unix": time.time(),
                "validated_cd": None,
                "backend": "OGL CUDA",
                "cuda_visible_devices": str(device),
                "stages": [],
            }
            try:
                marker = json.loads((case / "reuse_verified_mesh.json").read_text())
                for name, digest in marker["mesh_sha256"].items():
                    if (
                        hashlib.sha256(
                            (case / "constant/polyMesh" / name).read_bytes()
                        ).hexdigest()
                        != digest
                    ):
                        raise RuntimeError("Verified mesh hash mismatch")
                mpi_tmp = case / ".mpi-tmp"
                mpi_tmp.mkdir(exist_ok=True)
                case_env["OMPI_MCA_orte_tmpdir_base"] = str(mpi_tmp)

                def stage(
                    tool, log_name, extra=(), parallel=False, case=case, result=result
                ):
                    command = [tool, "-case", str(case), *extra]
                    if parallel:
                        command = ["mpirun", "-np", "2", *command, "-parallel"]
                    answer = run(
                        command,
                        case_env,
                        case / log_name,
                        172800,
                        guard=tool in ["simpleFoam", "pimpleFoam"],
                    )
                    result["stages"].append({"tool": tool, "log": log_name, **answer})
                    publish(
                        case,
                        last_stage=tool,
                        stage_log=log_name,
                        stage_exit=answer["exit_code"],
                    )
                    if answer["exit_code"] != 0:
                        raise RuntimeError(f"{tool}: {answer}")
                    return answer

                publish(case, status="checking_mesh")
                stage("checkMesh", "log.checkMesh", ["-meshQuality"])
                mesh_text = (case / "log.checkMesh").read_text()
                result["mesh_ok"] = "Mesh OK." in mesh_text
                if not result["mesh_ok"]:
                    raise RuntimeError("Strict mesh check rejected")
                result["cells"] = int(re.search(r"cells:\s+(\d+)", mesh_text)[1])
                if level:
                    (case / "system/decomposeParDict").write_text(
                        "FoamFile {version 2.0; format ascii; class dictionary; object decomposeParDict;}\n"
                        "numberOfSubdomains 2; method simple; simpleCoeffs {n (2 1 1); delta .001;} distributed no; roots ();\n"
                    )
                    stage("potentialFoam", "log.potentialFoam", ["-initialiseUBCs"])
                    stage("decomposePar", "log.decomposePar")
                start = latest(case)
                # Use the existing, checked CUDA solver definitions, replacing
                # coupling/relaxation. Final field aliases are needed by PIMPLE.
                from configurar_backend_gpu import configure

                configure(case)
                original_solution = (case / "system/fvSolution").read_text()
                original_schemes = (case / "system/fvSchemes").read_text()
                original_control = (case / "system/controlDict").read_text()
                for label, tool, count in [
                    ("standard_simple", "simpleFoam", 400),
                    ("pseudo_transient_lts", "pimpleFoam", 500),
                    ("steady_verification", "simpleFoam", 800),
                ]:
                    is_lts = tool == "pimpleFoam"
                    control = re.sub(
                        r"application\s+\w+;", f"application {tool};", original_control
                    )
                    control = re.sub(
                        r"startFrom\s+\w+;", "startFrom latestTime;", control
                    )
                    control = re.sub(
                        r"endTime\s+[0-9.eE+-]+;",
                        f"endTime {start + count:g};",
                        control,
                    )
                    control = re.sub(
                        r"writeInterval\s+\d+;", "writeInterval 50;", control, count=1
                    )
                    (case / "system/controlDict").write_text(control)
                    solution = re.sub(
                        r"SIMPLE\s*\{.*?\}\}",
                        'SIMPLE {nNonOrthogonalCorrectors 1; consistent no; residualControl {p 1e-5; U 1e-6; "(k|omega)" 1e-6;}}',
                        original_solution,
                        flags=re.DOTALL,
                    )
                    solution = re.sub(
                        r"relaxationFactors\s*\{fields\s*\{.*?\}\s*equations\s*\{.*?\}\}",
                        "relaxationFactors {fields {p .3;} equations {U .7; k .7; omega .7;}}",
                        solution,
                        flags=re.DOTALL,
                    )
                    if is_lts:
                        insertion = '\n pFinal {$p; relTol 0;} "(U|k|omega)Final" {solver GKOBiCGStab; executor cuda; verbose 0; tolerance 1e-9; relTol .001; maxIter 1000; updateRHS true; updateInitGuess true; adaptMinIter false; forceHostBuffer true; preconditioner {preconditioner BJ; maxBlockSize 1; caching 0;}}\n'
                        position = solution.index("\nSIMPLE")
                        closing = solution.rfind("}", 0, position)
                        solution = solution[:closing] + insertion + solution[closing:]
                        solution += "\nPIMPLE {momentumPredictor yes; nOuterCorrectors 2; nCorrectors 2; nNonOrthogonalCorrectors 1; consistent no; turbOnFinalIterOnly false; maxCo 2; maxDeltaT .05; rDeltaTSmoothingCoeff .1; rDeltaTDampingCoeff .2;}\n"
                        (case / "constant/dynamicMeshDict").write_text(
                            "FoamFile {version 2.0; format ascii; class dictionary; object dynamicMeshDict;}\ndynamicFvMesh staticFvMesh;\n"
                        )
                    (case / "system/fvSolution").write_text(solution)
                    (case / "system/fvSchemes").write_text(
                        original_schemes.replace(
                            "default steadyState;", "default localEuler;"
                        )
                        if is_lts
                        else original_schemes
                    )
                    stage_configs = case / "stage_inputs" / label
                    shutil.copytree(case / "system", stage_configs)
                    publish(case, status="running", stage=label, checkpoint=start)
                    logfile = "log." + label
                    stage_result = stage(tool, logfile, parallel=True)
                    text = (case / logfile).read_text(errors="replace")
                    cds = [
                        float(v)
                        for v in re.findall(r"^\s*Cd:\s+(\S+)", text, re.MULTILINE)
                    ]
                    span = (
                        (max(cds[-50:]) - min(cds[-50:]))
                        / max(abs(sum(cds[-50:]) / 50), 1e-12)
                        if len(cds) >= 50
                        else None
                    )
                    converged = not is_lts and "SIMPLE solution converged" in text
                    accepted = converged and span is not None and span < 0.01
                    result["stages"][-1].update(
                        label=label,
                        solver_converged=converged,
                        cd_span_last50=span,
                        accepted=accepted,
                        pseudo_time_not_physical=is_lts,
                    )
                    if not is_lts:
                        shutil.copy2(case / logfile, case / "log.simpleFoam")
                        result.update(
                            simpleFoam=stage_result,
                            solver_converged=converged,
                            cd_span_last50=span,
                            last_cd_diagnostic=cds[-1] if cds else None,
                        )
                    (case / "resultado_execucao.json").write_text(
                        json.dumps(result, indent=2) + "\n"
                    )
                    if accepted:
                        break
                    start = latest(case)
                stage(
                    "simpleFoam",
                    "log.yPlus",
                    ["-postProcess", "-func", "yPlus", "-latestTime"],
                    parallel=True,
                )
                result["yplus_exit_code"] = 0
                result["finished_unix"] = time.time()
                (case / "resultado_execucao.json").write_text(
                    json.dumps(result, indent=2) + "\n"
                )
                publish(
                    case,
                    status="accepted" if accepted else "finished_not_accepted",
                    finished_unix=time.time(),
                )
            except (
                OSError,
                ValueError,
                RuntimeError,
                subprocess.SubprocessError,
            ) as exc:
                result.update(error=str(exc), finished_unix=time.time())
                (case / "resultado_execucao.json").write_text(
                    json.dumps(result, indent=2) + "\n"
                )
                publish(case, status="failed", error=str(exc))
            # Collect each case's phase after every completed attempt. A rejected
            # solution remains explicitly labelled in the tables and histories.
            with lock:
                destination = args.destino / phases[level]
                with (args.destino / (phases[level] + "_collector.log")).open(
                    "a"
                ) as stream:
                    subprocess.run(
                        [
                            sys.executable,
                            str(repo / "scripts/coletar_comparacao_carrocerias.py"),
                            "--casos",
                            str(case.parent),
                            "--destino",
                            str(destination),
                        ],
                        stdout=stream,
                        stderr=subprocess.STDOUT,
                        check=False,
                    )

    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(solve, [0, 1]))
    state["status"] = "finished"
    publish("campaign", status="finished")


if __name__ == "__main__":
    main()
