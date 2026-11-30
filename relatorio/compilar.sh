#!/bin/bash
# Gera figuras e compila o relatório.
# Requer TeX Live com texlive-lang-portuguese, texlive-science.
set -euo pipefail
PYTHON=${PYTHON:-.venv/bin/python}
cd "$(dirname "$0")/.."
export MOTORHOME_SCENARIO=maxeon1560_cfd_modificado_20261130
"$PYTHON" relatorio/atualizar_tabelas.py > /dev/null
"$PYTHON" relatorio/gerar_complementos_termicos.py > /dev/null
"$PYTHON" relatorio/comparar_parametros.py > /dev/null
"$PYTHON" relatorio/gerar_figuras.py > /dev/null
# CAD preservado. As imagens CFD atuais provêm dos campos salvos e exportados.
"$PYTHON" relatorio/ilustrar_cfd_atual.py > /dev/null
"$PYTHON" relatorio/figura_cortina_i32.py > /dev/null
# Aplicar por último as correções da revisão (a rotina geral pode copiar figuras
# históricas). A viagem geográfica usa as saídas versionadas; não acessa a rede.
"$PYTHON" relatorio/revisar_calculos.py > /dev/null
"$PYTHON" relatorio/revisar_cfd_preliminar.py > /dev/null
"$PYTHON" relatorio/explicar_missao.py > /dev/null
"$PYTHON" -c 'import json,sys; sys.path.insert(0,"relatorio"); import revisar_viagem as r; r.write_tables(json.loads((r.OUT/"viagem_geografica.json").read_text()))'
"$PYTHON" relatorio/apresentar_viagem.py
"$PYTHON" relatorio/consolidar_referencia.py > /dev/null
"$PYTHON" relatorio/ilustrar_revisao_visual.py > /dev/null
"$PYTHON" relatorio/revisar_anotacoes_visuais.py > /dev/null
"$PYTHON" relatorio/gerar_anexo_codigos.py > /dev/null
cd relatorio
latexmk -pdf -interaction=nonstopmode -halt-on-error relatorio.tex
ls -la relatorio.pdf
