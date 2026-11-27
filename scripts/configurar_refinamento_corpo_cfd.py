"""Refine body, underbody and near wake without extrusion on fresh fine cases."""

import argparse
import json
import re
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--casos", type=Path, required=True)
    parser.add_argument(
        "--origem", type=Path, help="Accepted initial-grid cases for field continuation"
    )
    args = parser.parse_args()
    regions = {
        "underbodyRefinement": {"min": [-4, -1.5, 0], "max": [4, 1.5, 0.8], "level": 5},
        "nearWakeRefinement": {"min": [-8, -1.5, 0], "max": [-2, 1.5, 3.2], "level": 4},
    }
    for case in sorted(args.casos.iterdir()):
        config = case / "entrada_comparacao.json"
        if not config.exists():
            continue
        if (case / "constant/polyMesh").exists() or (
            case / "log.snappyHexMesh"
        ).exists():
            raise RuntimeError(f"Refuse to alter a mesh already generated: {case}")
        path = case / "system/snappyHexMeshDict"
        text = path.read_text().replace("addLayers true;", "addLayers false;")
        text, count = re.subn(
            r"aurora \{level \(\d+ \d+\);", "aurora {level (6 6);", text
        )
        if count != 1:
            raise ValueError(f"Expected one body surface definition: {case}")
        for name, region in regions.items():
            if name not in text:
                lower = " ".join(map(str, region["min"]))
                upper = " ".join(map(str, region["max"]))
                text = text.replace(
                    "geometry {",
                    f"geometry {{{name} {{type searchableBox; min ({lower}); max ({upper});}}",
                    1,
                )
                text = text.replace(
                    "refinementRegions {",
                    f"refinementRegions {{{name} {{mode inside; levels ((1E15 {region['level']}));}}",
                    1,
                )
        path.write_text(text)
        spec = json.loads(config.read_text())
        spec.update(
            {
                "surface_levels": [6, 6],
                "requested_layers": 0,
                "minimum_layer_stack_relative": None,
                "wall_layer_protocol": "No extrusion; finer body/underbody/near-wake cells with wall functions",
                "fine_revision": "77x28x14 background, body 6/6, underbody 5, near wake 4; strict mesh checks unchanged",
                "additional_refinement_regions": regions,
            }
        )
        spec["warm_start_source_case"] = str(
            (args.origem or args.casos.parent / "precision_v1_quality") / case.name
        )
        config.write_text(json.dumps(spec, indent=2) + "\n")


if __name__ == "__main__":
    main()
