"""Compare the selected CAD silhouette with a digitised manufacturer illustration."""

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import trimesh
from matplotlib.collections import PolyCollection


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--destino", type=Path, required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    delivery = root / "entregas/comparacao_carrocerias_2026-11-27"
    source = root / "config/perfil_educato_ilustracao_2026-11-27.json"
    profile = json.loads(source.read_text())
    pixels = np.array(profile["profile_pixels"])
    x = (pixels[:, 0] - profile["front_datum_x_px"]) / (
        profile["front_datum_x_px"] - profile["rear_datum_x_px"]
    ) * 5.998 + 2.49999237
    z = (
        (profile["ground_y_px"] - pixels[:, 1])
        / (profile["ground_y_px"] - profile["roof_y_px"])
        * 2.612
    )
    model = delivery / "cad/modificado.glb"
    mesh = trimesh.load(model, force="scene").to_mesh()
    args.destino.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.5), layout="constrained")
    for axis in axes:
        axis.add_collection(
            PolyCollection(
                mesh.triangles[:, :, [0, 2]],
                facecolor="#8db4d3",
                edgecolor="none",
                alpha=0.8,
            )
        )
        axis.plot(
            x,
            z,
            color="#b74220",
            linestyle="--",
            lw=2.3,
            label="Perfil digitalizado da ilustração Fiat (aproximado)",
        )
        axis.set_aspect("equal")
        axis.grid(alpha=0.2)
        axis.set_xlabel("X [m], frente à direita")
        axis.set_ylabel("Z [m]")
    axes[0].set(
        xlim=(-3.7, 2.7),
        ylim=(-0.05, 3),
        title="CAD modificado e referência ilustrativa em escala comum",
    )
    axes[1].set(
        xlim=(0, 2.65),
        ylim=(0.75, 2.9),
        title="Ampliação da cabine / transição para o teto",
    )
    axes[1].legend(loc="lower left", fontsize=8)
    axes[1].annotate(
        "O perfil do CAD fica mais alto\nneste trecho da cabine",
        xy=(1, 2.45),
        xytext=(0.12, 2.76),
        arrowprops={"arrowstyle": "->"},
        fontsize=9,
    )
    fig.suptitle(
        "Inspeção da “testa” — hipótese geométrica, não causa CFD isolada", fontsize=14
    )
    fig.supxlabel(
        "Azul: modelo usado no CFD. Tracejado: ilustração Fiat normalizada a 5,998 × 2,612 m; não é escaneamento OEM.\nAdaptação existente: trecho acima de Z=1,35 m esticado verticalmente em aproximadamente 41%.",
        fontsize=9,
    )
    for suffix in ["png", "pdf"]:
        fig.savefig(
            args.destino / ("perfil_cabine_modificado_vs_ilustracao." + suffix), dpi=160
        )
    metadata = {
        "model": str(model),
        "manufacturer_profile": str(source),
        "same_overall_dimensions_alignment": True,
        "upper_vertical_scale": (2.612 - 1.35) / (2.2451677322387695 - 1.35),
        "limits": [
            "Manual illustration digitisation, not physical body measurement",
            "Does not isolate drag contribution",
            "No geometry modified",
        ],
    }
    (args.destino / "perfil_cabine_metodo.json").write_text(
        json.dumps(metadata, indent=2) + "\n"
    )


if __name__ == "__main__":
    main()
