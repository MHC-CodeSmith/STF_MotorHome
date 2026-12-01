"""Referência única do relatório; históricos permanecem preservados."""
import json
import os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SCENARIO='maxeon1560_cfd_modificado_20261130'
E=ROOT/'entregas/integrado_maxeon1560_cfd_modificado'
HISTORICAL=ROOT/'entregas/integrado_maxeon1560'
def config():
    return json.loads((E/'parametros_resolvidos.json').read_text())
