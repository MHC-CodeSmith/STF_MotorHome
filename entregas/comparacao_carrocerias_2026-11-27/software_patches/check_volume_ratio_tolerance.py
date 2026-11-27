"""Apply the documented 0.2% checking tolerance, retaining the .05 construction target."""

import argparse
import json
import re
import shutil
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--cache", type=Path, required=True)
parser.add_argument("--archive", type=Path, required=True)
args = parser.parse_args()
for phase in ["precision_v1_quality", "precision_v2_quality"]:
    for case in sorted((args.cache / phase).iterdir()):
        config = case / "entrada_comparacao.json"
        if not config.exists():
            continue
        path = case / "system/meshQualityDict"
        text, count = re.subn(
            r"minVolRatio\s+[^;]+;", "minVolRatio .0499;", path.read_text()
        )
        if count != 1:
            raise ValueError(f"Expected one volume ratio check: {case}")
        path.write_text(text)
        spec = json.loads(config.read_text())
        spec["mesh_construction_min_volume_ratio"] = 0.05
        spec["mesh_check_min_volume_ratio"] = 0.0499
        config.write_text(json.dumps(spec, indent=2) + "\n")
        destination = args.archive / "entradas_cfd" / phase / case.name
        shutil.copy2(path, destination / "system/meshQualityDict")
        shutil.copy2(config, destination / config.name)
