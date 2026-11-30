# Ajuste editorial e visual — 30/11/2026

Pedido: usar a tipografia/capa do template enviado por texto, preservando as
seções próprias. Remover a referência ao outro relatório, abrir a introdução
pela proposta da disciplina e acrescentar apoio visual útil.

Feito: Computer Modern 12 pt, capa EESC/USP com os logotipos anexados, nomes
completos do template e correções Mateus Alonso/13695553 e Eduardo
Guimarães/13679040. Herick permanece sem NUSP, não informado. O exemplo fictício
Silva2024 não foi incorporado. Corpo, revisão bibliográfica, método, resultados,
síntese e anexo de códigos mantêm a organização do Aurora.

Introdução e justificativa CFD reescritas em voz própria; nota/citação/bibliografia
do outro relatório removidas. Limitações numéricas e fontes primárias preservadas.
Vista das chapas soltas substituída pelo banco na montagem; caminho dos esforços
explicado no chassi. Duas fotos oficiais novas (Brembo/Bosch), com recibos em
`relatorio/figuras/produtos/fontes.json`. Três gráficos novos de balanço da missão,
energia de frenagem e fluxos térmicos da bateria; origens e balanços em
`relatorio/dados_revisao/figuras_visuais.json`.

`relatorio/ilustrar_revisao_visual.py` reproduz gráficos e banco, sem novas
simulações. Cinco GLB existentes foram recuperados da worktree CFD; caminhos e
hashes em `fontes_cad_figura_banco.json`. Deck e geometria não foram modificados.
Corrigidos valores antigos no texto: pico dos freios no PBT315,41°C e altura
da carroceria na síntese2,592m; usam resultados/dimensões já adotados.

Parâmetros, macros de resultados e referência Cd/Aref preservados. YAML SHA
762e0fd47adc68fc21d42fb7efb8bfd97bbadbcaeead359508844d432d27e048.
Snapshot histórico SHA455077ebe46b44dbb290ea1449a76a72e0f9354de82d8efb0abdd261300c99d7.
Edição anterior122p guardada na entrega/`antes_ajuste_visual_2026-11-30/`.
Entrega atual: `/home/hipolito/artifacts/aurora_revisao_integral_2026-11-29/`.
Não executar novos ensaios/CFD nem publicar/commit/push nesta rodada.
