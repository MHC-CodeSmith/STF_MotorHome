"""Render an uncompressed OpenFOAM VTP plane without requiring VTK bindings."""

import argparse
import base64
import json
import xml.etree.ElementTree as ET
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.tri as mtri


def array(node):
    types = {"Float32": "<f4", "Float64": "<f8", "Int32": "<i4", "Int64": "<i8"}
    dtype = types[node.attrib["type"]]
    if node.attrib["format"] == "ascii":
        return np.fromstring(node.text, sep=" ", dtype=dtype)
    if node.attrib["format"] != "binary":
        raise ValueError("Only inline uncompressed VTP arrays are supported")
    raw = base64.b64decode("".join(node.itertext()).strip())
    length = int(np.frombuffer(raw[:8], dtype="<u8")[0])
    # v2412's sampled-surface writer may multiply the connectivity byte count
    # by sizeof(label) twice. Validate actual connectivity against offsets below.
    connectivity_header_bug = (
        node.attrib.get("Name") == "connectivity"
        and node.attrib["type"] == "Int32"
        and length == 4 * (len(raw) - 8)
    )
    if length != len(raw) - 8 and not connectivity_header_bug:
        raise ValueError("VTP binary length does not match UInt64 header")
    return np.frombuffer(raw[8:], dtype=dtype)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vtp", type=Path, required=True)
    parser.add_argument("--destino", type=Path, required=True)
    parser.add_argument("--velocidade", type=float, default=22.2222222222)
    parser.add_argument("--estado", default="Diagnóstico: solução ainda não convergida")
    args = parser.parse_args()
    root = ET.parse(args.vtp).getroot()
    if root.attrib.get("compressor") or root.attrib.get("header_type") != "UInt64":
        raise ValueError("Expected uncompressed UInt64 VTP")
    piece = root.find("PolyData/Piece")
    points = array(piece.find("Points/DataArray")).reshape(-1, 3)
    polys = {n.attrib["Name"]: array(n) for n in piece.findall("Polys/DataArray")}
    if (
        len(polys["offsets"]) != int(piece.attrib["NumberOfPolys"])
        or polys["offsets"][-1] != len(polys["connectivity"])
        or np.any(np.diff(polys["offsets"]) < 3)
        or polys["connectivity"].min() < 0
        or polys["connectivity"].max() >= len(points)
    ):
        raise ValueError("VTP polygon offsets or point indices are invalid")
    fields = {n.attrib["Name"]: array(n) for n in piece.findall("PointData/DataArray")}
    triangles = []
    start = 0
    for end in polys["offsets"]:
        face = polys["connectivity"][start:end]
        triangles.extend(
            (face[0], face[i], face[i + 1]) for i in range(1, len(face) - 1)
        )
        start = end
    triangles = np.asarray(triangles)
    x, z = points[:, 0], points[:, 2]
    a, b, c = triangles.T
    area2 = (x[b] - x[a]) * (z[c] - z[a]) - (x[c] - x[a]) * (z[b] - z[a])
    tri = mtri.Triangulation(x, z, triangles[np.abs(area2) > 1e-12])
    speed = np.linalg.norm(fields["U"].reshape(-1, 3), axis=1) / args.velocidade
    cp = fields["p"] / (0.5 * args.velocidade**2)
    fig, axes = plt.subplots(2, 1, figsize=(12, 7), layout="constrained")
    for ax, values, label, limits, cmap in zip(
        axes,
        [speed, cp],
        [r"$|U|/U_\infty$", r"$C_p=(p-p_\infty)/(\frac{1}{2}\rho U_\infty^2)$"],
        [(0, 2), (-3, 1)],
        ["viridis", "coolwarm"],
        strict=True,
    ):
        image = ax.tripcolor(
            tri, values, shading="gouraud", cmap=cmap, vmin=limits[0], vmax=limits[1]
        )
        fig.colorbar(image, ax=ax, label=label, extend="both")
        ax.set(xlim=(-10, 4), ylim=(0, 3.5), ylabel="z (m)", aspect="equal")
        ax.annotate(
            "Escoamento", xy=(1, 3), xytext=(3, 3), arrowprops={"arrowstyle": "->"}
        )
    axes[-1].set_xlabel("x (m)")
    time_node = root.find("PolyData/FieldData/DataArray[@Name='TimeValue']")
    iteration = float(array(time_node)[0])
    fig.suptitle(f"Plano central y=0 · iteração {iteration:g}\n{args.estado}")
    args.destino.parent.mkdir(parents=True, exist_ok=True)
    for extension in ["png", "pdf"]:
        fig.savefig(args.destino.with_suffix("." + extension), dpi=180)
    args.destino.with_suffix(".json").write_text(
        json.dumps(
            {
                "source_vtp": str(args.vtp),
                "iteration": iteration,
                "status": args.estado,
                "plane": "y=0",
                "pressure_field": "kinematic p; p_infinity=0",
                "speed_m_s": args.velocidade,
                "speed_ratio_range": [float(speed.min()), float(speed.max())],
                "cp_range": [float(cp.min()), float(cp.max())],
                "physical_validation": False,
            },
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    main()
