"""Run physical-time URANS from the modified pair's saved steady fields.

This is a distinct numerical investigation, not a relabelling of failed SIMPLE
convergence. Physical-time force averages require independent checks.
"""

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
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
    root = cache / "modified_physical_time_20261129"
    root.mkdir(exist_ok=False)
    args.destino.mkdir(parents=True, exist_ok=True)
    env = ambiente(cache / "software/openfoam2412")
    env["LD_LIBRARY_PATH"] = os.pathsep.join(
        [
            str(cache / "software/ogl-install/lib"),
            "/usr/local/cuda/lib64",
            env["LD_LIBRARY_PATH"],
        ]
    )
    env["OMPI_MCA_hwloc_base_binding_policy"] = "none"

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

    def solve(item):
        device, source = item
        case = root / source.name
        case.mkdir()
        result = {
            "started_unix": time.time(),
            "source_case": str(source),
            "source_checkpoint": 7700,
            "source_is_initial_guess_only": True,
            "cuda_visible_devices": device,
            "physical_validation": False,
            "steady_convergence_claimed": False,
            "status": "preparing",
        }

        def save():
            temporary = args.destino / (case.name + ".tmp")
            temporary.write_text(json.dumps(result, indent=2) + "\n")
            temporary.replace(args.destino / (case.name + ".json"))

        try:
            for name in ["system", "constant"]:
                shutil.copytree(source / name, case / name, copy_function=copyfile)
            # Keep unchanged physical geometry/BC evidence; only reset the time origin.
            spec = json.loads((source / "entrada_comparacao.json").read_text())
            spec.update(
                {
                    "method": "physical-time URANS kOmegaSST, backward PIMPLE",
                    "initial_condition_from_unaccepted_steady_fields": True,
                    "physical_time_end_s": 2.7,
                    "discard_before_s": 0.54,
                    "max_Courant": 2,
                    "backend": "native CPU GAMG pressure + OGL CUDA velocity/turbulence",
                    "validated_cd": None,
                }
            )
            (case / "entrada_comparacao.json").write_text(
                json.dumps(spec, indent=2) + "\n"
            )
            for processor in sorted(source.glob("processor[0-9]*")):
                target = case / processor.name
                target.mkdir()
                shutil.copytree(
                    processor / "constant", target / "constant", copy_function=copyfile
                )
                initial = target / "0"
                initial.mkdir()
                for field in ["U", "p", "phi", "k", "omega", "nut"]:
                    copyfile(processor / "7700" / field, initial / field)
            old_solution = (source / "system/fvSolution").read_text()
            gpu_start = old_solution.index(' "(U|k|omega)"')
            gpu_end = old_solution.index("\n}", gpu_start)
            gpu_solver = old_solution[gpu_start:gpu_end]
            solution = "FoamFile {version 2.0; format ascii; class dictionary; object fvSolution;}\nsolvers {\n"
            solution += "p {solver GAMG; tolerance 1e-8; relTol .01; smoother GaussSeidel; cacheAgglomeration true; maxIter 1000;}\npFinal {$p; relTol 0;}\n"
            solution += (
                gpu_solver
                + "\n"
                + gpu_solver.replace('"(U|k|omega)"', '"(U|k|omega)Final"')
                + "\n}\n"
            )
            solution += "PIMPLE {momentumPredictor yes; nOuterCorrectors 2; nCorrectors 2; nNonOrthogonalCorrectors 1; consistent no; turbOnFinalIterOnly false;}\n"
            solution += 'relaxationFactors {equations {".*" 1;}}\n'
            (case / "system/fvSolution").write_text(solution)
            schemes = (
                (source / "system/fvSchemes")
                .read_text()
                .replace("default steadyState;", "default backward;")
            )
            schemes = schemes.replace(
                "bounded Gauss linearUpwind", "Gauss linearUpwind"
            ).replace("bounded Gauss upwind", "Gauss upwind")
            (case / "system/fvSchemes").write_text(schemes)
            control = (source / "system/controlDict").read_text()
            for pattern, replacement in [
                (r"application\s+\w+;", "application pimpleFoam;"),
                (r"startFrom\s+\w+;", "startFrom startTime;"),
                (r"startTime\s+[0-9.eE+-]+;", "startTime 0;"),
                (r"endTime\s+[0-9.eE+-]+;", "endTime 2.7;"),
                (r"deltaT\s+[0-9.eE+-]+;", "deltaT .0001;"),
                (r"writeControl\s+\w+;", "writeControl adjustableRunTime;"),
                (r"writeInterval\s+[0-9.eE+-]+;", "writeInterval .1;"),
                (r"timePrecision\s+\d+;", "timePrecision 12;"),
            ]:
                # Only change global write options; force/extrema objects retain
                # their timeStep schedules so force records have every time step.
                control = re.sub(pattern, replacement, control, count=1)
            control += "\nadjustTimeStep yes; maxCo 2; maxDeltaT .002;\n"
            # fieldAverage starts after two vehicle-length convection times.
            position = control.index("functions {") + len("functions {")
            average = '\nphysicalMean {type fieldAverage; libs ("libfieldFunctionObjects.so"); timeStart .54; executeControl timeStep; executeInterval 1; writeControl writeTime; restartOnRestart false; fields (U {mean on; prime2Mean off; base time;} p {mean on; prime2Mean off; base time;});}\n'
            control = control[:position] + average + control[position:]
            (case / "system/controlDict").write_text(control)
            (case / "constant/dynamicMeshDict").write_text(
                "FoamFile {version 2.0; format ascii; class dictionary; object dynamicMeshDict;}\ndynamicFvMesh staticFvMesh;\n"
            )
            case_env = env.copy()
            case_env["CUDA_VISIBLE_DEVICES"] = str(device)
            (case / ".mpi-tmp").mkdir()
            case_env["OMPI_MCA_orte_tmpdir_base"] = str(case / ".mpi-tmp")
            for name in ["fvSolution", "fvSchemes", "controlDict"]:
                process = subprocess.run(
                    ["foamDictionary", str(case / "system" / name)],
                    env=case_env,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.PIPE,
                    text=True,
                    check=False,
                )
                if process.returncode:
                    raise RuntimeError(f"Dictionary parse: {name}: {process.stderr}")
            result.update(
                status="running",
                input_sha256={
                    name: hashlib.sha256(
                        (case / "system" / name).read_bytes()
                    ).hexdigest()
                    for name in ["fvSolution", "fvSchemes", "controlDict"]
                },
            )
            save()
            print(
                json.dumps({"case": case.name, "status": "running", "device": device}),
                flush=True,
            )
            answer = run(
                ["mpirun", "-np", "2", "pimpleFoam", "-case", str(case), "-parallel"],
                case_env,
                case / "log.pimpleFoam",
                172800,
                guard=True,
                guard_after_time=0.01,
            )
            result.update(
                status="finished" if answer["exit_code"] == 0 else "failed",
                solver=answer,
                finished_unix=time.time(),
            )
        except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
            result.update(status="failed", error=str(exc), finished_unix=time.time())
        save()
        print(json.dumps(result), flush=True)

    sources = sorted((cache / "modified_recovery_v1_20261129").glob("02_modificado_*"))
    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(solve, enumerate(sources)))


if __name__ == "__main__":
    main()
