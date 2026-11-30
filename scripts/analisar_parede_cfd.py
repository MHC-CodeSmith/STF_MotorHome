"""Summarize wall y+ by surface area from binary OpenFOAM processor fields."""

import argparse
import json
import re
from pathlib import Path

import numpy as np


def array(data, dtype, start=0, components=1):
    match = re.search(rb"\n([0-9]+)\n\(", data[start:])
    if match is None:
        raise ValueError("Expected a binary OpenFOAM list")
    count = int(match[1])
    offset = start + match.end()
    values = np.frombuffer(data, dtype=dtype, count=count * components, offset=offset)
    return values, offset + count * components * np.dtype(dtype).itemsize


def wall_areas(mesh, start, count):
    point_data = (mesh / "points").read_bytes()
    if (
        b'"LSB;label=32;scalar=64"' not in point_data
        or b"binary" not in point_data[:800]
    ):
        raise ValueError("Only binary DP/Int32 meshes are supported")
    points, _ = array(point_data, "<f8", components=3)
    points = points.reshape(-1, 3)
    data = (mesh / "faces").read_bytes()
    offsets, end = array(data, "<i4")
    vertices, _ = array(data, "<i4", start=end)
    selected = offsets[start : start + count + 1]
    first, last = int(selected[0]), int(selected[-1])
    positions = points[vertices[first:last]]
    following = np.roll(positions, -1, axis=0)
    following[selected[1:] - first - 1] = positions[selected[:-1] - first]
    products = np.cross(positions, following)
    normals = np.add.reduceat(products, selected[:-1] - first)
    return 0.5 * np.linalg.norm(normals, axis=1)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--caso", type=Path, required=True)
    args = p.parse_args()
    processors = sorted(args.caso.glob("processor[0-9]*")) or [args.caso]
    rows = {}
    times = []
    for processor in processors:
        available = []
        for path in processor.iterdir():
            try:
                value = float(path.name)
            except ValueError:
                continue
            if (path / "yPlus").exists():
                available.append((value, path))
        if not available:
            raise FileNotFoundError(
                f"No yPlus output in {processor}; run postProcess first"
            )
        time_value, latest = max(available)
        times.append(time_value)
        data = (latest / "yPlus").read_bytes()
        mesh = processor / "constant/polyMesh"
        boundary = (mesh / "boundary").read_text(errors="replace")
        for name, faces, start in re.findall(
            r"(\w+)\s*\{[^}]*?nFaces\s+(\d+);\s*startFace\s+(\d+);",
            boundary,
            re.DOTALL,
        ):
            if name != "ground" and not name.startswith(("aurora", "pv")):
                continue
            count = int(faces)
            if not count:
                continue
            patch = re.search(rb"\n\s*" + name.encode() + rb"\s*\{", data)
            if patch is None:
                raise ValueError(f"Missing wall patch {name}")
            match = re.search(rb"value\s+(uniform|nonuniform)\s+", data[patch.end() :])
            if match is None:
                raise ValueError(f"No value for {name}")
            value_offset = patch.end() + match.end()
            if match[1] == b"uniform":
                scalar = float(data[value_offset:].split(b";", 1)[0])
                values = np.full(count, scalar)
            else:
                block = re.search(rb"List<scalar>\s+(\d+)\s*\(", data[value_offset:])
                if block is None or int(block[1]) != count:
                    raise ValueError(f"Unexpected wall field length for {name}")
                values = np.frombuffer(
                    data, dtype="<f8", count=count, offset=value_offset + block.end()
                )
            areas = wall_areas(mesh, int(start), count)
            if (
                not np.all(np.isfinite(values))
                or not np.all(np.isfinite(areas))
                or np.any(areas <= 0)
            ):
                raise ValueError(f"Invalid wall field or face area for {name}")
            record = rows.setdefault(
                name,
                {
                    "area_m2": 0.0,
                    "weighted_sum": 0.0,
                    "bins_area_m2": [0.0] * 4,
                    "min": float("inf"),
                    "max": 0.0,
                },
            )
            record["area_m2"] += float(areas.sum())
            record["weighted_sum"] += float(np.dot(areas, values))
            record["min"] = min(record["min"], float(values.min()))
            record["max"] = max(record["max"], float(values.max()))
            for index, mask in enumerate(
                [
                    values < 5,
                    (values >= 5) & (values < 30),
                    (values >= 30) & (values <= 300),
                    values > 300,
                ]
            ):
                record["bins_area_m2"][index] += float(areas[mask].sum())
    if len(set(times)) != 1:
        raise ValueError("Processor yPlus outputs have different time labels")
    for record in rows.values():
        record["area_weighted_mean"] = record.pop("weighted_sum") / record["area_m2"]
        record["area_fractions"] = dict(
            zip(
                ["below_5", "5_to_30", "30_to_300", "above_300"],
                [v / record["area_m2"] for v in record.pop("bins_area_m2")],
            )
        )
    result = {
        "time": times[0],
        "patches": rows,
        "scope": "Descriptive y+ ranges, not a universal validity test for wall functions",
        "physical_validation": False,
    }
    (args.caso / "yplus_por_area.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
