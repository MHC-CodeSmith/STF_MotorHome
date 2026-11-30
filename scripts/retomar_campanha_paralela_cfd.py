"""Run six independent coarse cases and build all missing fine meshes concurrently.

Previous attempts remain immutable. Fine solves use independent initial fields and
bounded GPU slots, so a rejected coarse solve cannot cancel another geometry.
"""

import argparse
import json
import re
import shutil
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--destino", type=Path, required=True)
    args = parser.parse_args()
    cache = args.cache.resolve()
    repo = Path(__file__).resolve().parents[1]
    args.destino.mkdir(parents=True, exist_ok=True)
    phases = ["precision_parallel_v1_20261128", "precision_parallel_v2_20261128"]
    prefix = cache / "software/openfoam2412"
    gpu_lib = cache / "software/ogl-install/lib"
    state = {"started_unix": time.time(), "status": "preparing", "jobs": {}}
    lock = threading.Lock()
    gpu_slots = [threading.Semaphore(3), threading.Semaphore(3)]
    fine_acquisition_locks = [threading.Lock(), threading.Lock()]

    def update(key, **values):
        with lock:
            state["jobs"].setdefault(key, {}).update(values)
            state["updated_unix"] = time.time()
            temporary = args.destino / "scheduler.tmp"
            temporary.write_text(json.dumps(state, indent=2) + "\n")
            temporary.replace(args.destino / "scheduler.json")
        print(json.dumps({"job": key, **values}), flush=True)

    def clone_file(source, target):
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

    # Clone into new directories; retain every original result and checkpoint.
    cases = []
    for level, original in enumerate(["precision_v1_quality", "precision_v2_quality"]):
        target_root = cache / phases[level]
        target_root.mkdir(exist_ok=False)
        source_cases = sorted(
            c
            for c in (cache / original).iterdir()
            if (c / "entrada_comparacao.json").exists()
        )
        for index, source in enumerate(source_cases):
            case = target_root / source.name
            shutil.copytree(
                source,
                case,
                copy_function=clone_file,
                ignore=shutil.ignore_patterns(".mpi-tmp"),
            )
            resume = level == 0 and index < 2
            previous = case / "previous_attempt"
            previous.mkdir()
            for name in [
                "log.checkMesh",
                "log.potentialFoam",
                "log.decomposePar",
                "log.simpleFoam",
                "log.yPlus",
                "resultado_execucao.json",
            ]:
                if (case / name).exists():
                    (case / name).rename(previous / name)
            if (case / "postProcessing").exists():
                (case / "postProcessing").rename(previous / "postProcessing")
            spec_path = case / "entrada_comparacao.json"
            spec = json.loads(spec_path.read_text())
            old_warm_start = spec.pop("warm_start_source_case", None)
            spec.update(
                {
                    "restart_revision": "parallel-independent-20261128",
                    "previous_case": str(source),
                    "previous_warm_start_source": old_warm_start,
                    "warm_start_disabled_reason": "Fine cases run independently of coarse acceptance",
                    "U_k_omega_relaxation": 0.3,
                    "solver_end_iteration": 6000,
                    "resumed_from_checkpoint": resume,
                    "validated_cd": None,
                }
            )
            spec_path.write_text(json.dumps(spec, indent=2) + "\n")
            solution = case / "system/fvSolution"
            solution.write_text(
                re.sub(
                    r"equations\s*\{U \.5; k \.5; omega \.5;\}",
                    "equations {U .3; k .3; omega .3;}",
                    solution.read_text(),
                )
            )
            control = case / "system/controlDict"
            control.write_text(
                re.sub(r"endTime\s+3000;", "endTime 6000;", control.read_text())
            )
            key = phases[level] + "/" + case.name
            update(
                key,
                status="waiting_for_gpu" if level == 0 else "waiting_for_mesh",
                device=index % 2,
                resumed=resume,
                mesh_verified=(case / "reuse_verified_mesh.json").exists(),
            )
            cases.append((level, index, case, resume, key))

    def invoke(script, argv, output):
        with output.open("x") as stream:
            proc = subprocess.Popen(
                [sys.executable, str(repo / "scripts" / script), *map(str, argv)],
                cwd=repo,
                stdout=stream,
                stderr=subprocess.STDOUT,
            )
            return proc.wait()

    def solve(item):
        level, index, case, resume, key = item
        device = index % 2
        acquired = 3 if level else 1
        if level:
            # Serialize acquisition of three tokens to avoid two fine jobs
            # each holding a partial allocation and waiting on one another.
            with fine_acquisition_locks[device]:
                for _ in range(acquired):
                    gpu_slots[device].acquire()
        else:
            gpu_slots[device].acquire()
        try:
            # A fine job owns the whole device's CFD allowance. Existing desktop
            # and robotics processes are not terminated or reconfigured.
            if level:
                wait_started = time.monotonic()
                while True:
                    sample = subprocess.run(
                        [
                            "nvidia-smi",
                            "-i",
                            str(device),
                            "--query-gpu=memory.free",
                            "--format=csv,noheader,nounits",
                        ],
                        capture_output=True,
                        text=True,
                        check=True,
                    )
                    free = int(sample.stdout.strip())
                    if free >= 7500:
                        break
                    update(key, status="waiting_for_gpu_memory", free_mib=free)
                    if time.monotonic() - wait_started > 3600:
                        raise RuntimeError(
                            "Insufficient GPU memory for independent fine solve"
                        )
                    time.sleep(20)
            update(key, status="running", started_unix=time.time())
            argv = [
                "--casos",
                case.parent,
                "--prefixo",
                prefix,
                "--gpu-lib",
                gpu_lib,
                "--workers",
                1,
                "--mpi",
                2,
                "--devices",
                device,
                "--inicio",
                index,
                "--fim",
                index + 1,
                "--timeout-s",
                172800,
            ]
            argv += ["--resume-latest"] if resume else ["--potential"]
            code = invoke(
                "executar_comparacao_carrocerias.py", argv, case / "parallel_runner.log"
            )
            update(
                key,
                status="accepted" if code == 0 else "finished_not_accepted",
                returncode=code,
                finished_unix=time.time(),
            )
        except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
            update(key, status="failed", error=str(exc), finished_unix=time.time())
        finally:
            for _ in range(acquired):
                gpu_slots[device].release()

    def mesh_and_solve(item):
        _level, index, case, _resume, key = item
        try:
            if not (case / "reuse_verified_mesh.json").exists():
                with mesh_slots:
                    if shutil.disk_usage(cache).free < 25 * 1024**3:
                        raise RuntimeError("Less than 25 GiB free; preserve host disk")
                    update(key, status="meshing", mesh_started_unix=time.time())
                    code = invoke(
                        "preparar_malhas_campanha.py",
                        [
                            "--casos",
                            case.parent,
                            "--prefixo",
                            prefix,
                            "--workers",
                            1,
                            "--inicio",
                            index,
                            "--fim",
                            index + 1,
                        ],
                        case / "parallel_mesher.log",
                    )
                    if code or not (case / "reuse_verified_mesh.json").exists():
                        raise RuntimeError(
                            f"Fine mesh failed, exit {code}; other cases continue"
                        )
            update(key, status="waiting_for_gpu", mesh_verified=True)
            solve(item)
        except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
            update(key, status="failed", error=str(exc), finished_unix=time.time())

    mesh_slots = threading.Semaphore(2)
    state["status"] = "running"
    # Start all six coarse solves first. Every fine case has its own independent
    # task; two CPU mesh builders run alongside the six small GPU solves.
    with ThreadPoolExecutor(max_workers=12) as pool:
        futures = [pool.submit(solve, item) for item in cases if item[0] == 0]
        futures += [pool.submit(mesh_and_solve, item) for item in cases if item[0] == 1]
        for future in as_completed(futures):
            future.result()

    for phase, folder in zip(phases, ["v1_parallel", "v2_parallel"]):
        code = invoke(
            "coletar_comparacao_carrocerias.py",
            ["--casos", cache / phase, "--destino", args.destino / folder],
            args.destino / (folder + "_collector.log"),
        )
        update(
            "collection_" + phase,
            status="collected" if code == 0 else "collection_failed",
            returncode=code,
        )
    state["status"] = "finished"
    state["finished_unix"] = time.time()
    update(
        "campaign",
        status="finished",
        accepted=sum(j.get("status") == "accepted" for j in state["jobs"].values()),
    )


if __name__ == "__main__":
    main()
