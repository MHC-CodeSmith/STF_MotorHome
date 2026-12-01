# Aurora Solar — fechamento do texto final

- [Relatório limpo](relatorio.pdf): **136 páginas**, memórias p73 e códigos p79.
- [Mudanças em amarelo](Aurora_Solar_Revisado_Destaques_Amarelos.pdf): somente esta
  rodada contra a main11e8bfc, após o PR14. Sem acumular destaques anteriores.
  Texto inserido/substituído destacado; imagens novas/regeneradas com borda.
  Sumário, rodapés e texto apenas deslocado não são marcados.
- [Antes/depois](Aurora_Solar_Antes_e_Depois.pdf): inclui exclusões e motivos.
- [Projeto limpo para Overleaf](Aurora_Solar_Overleaf.zip): importar, selecionar
  `main.tex` e compilar com pdfLaTeX. [Conferência](../docs/ENTREGA_OVERLEAF_2026-11-30.md).
- [Checklist dos69apontamentos](../docs/ANOTACOES_E_PERGUNTAS_REVISAO_RELATORIO.md)
  e [validação final](../docs/VALIDACAO_FECHAMENTO_TEXTO_FINAL.json).

Retenção, ventilação e acesso ao inversor dimensionados; redação final sem
recados de revisão. Lavanderia representada por envelope elétrico explícito:
768combinações,504patamares e agenda semanal admitida pelo inversor. O comparável
RV120V não é declarado instalado na rede220V. Energia semanal preservada.
A agenda final9–12h leva a7000km em218,8dias eChuí7511,3km em230,8dias,
com reservas respeitadas, zero recarga externa e toda a demanda atendida no modelo.
O nominal no dia prescrito continua209,8dias. A CFD permanece preliminar.

Apêndice:40originais/4823linhas;24arquivos de apoio abreviados com`...`,
4117linhas exibidas;13núcleos numéricos e3dicionáriosCFD integrais.
Todos os40arquivos completos continuam no repositório e noZIP.
313testes,Ruff e dois verificadores aprovados;zero avisos LaTeX/overfull.

Retomada: [estado e comandos](../docs/RETOMADA_FECHAMENTO_TEXTO_FINAL.md).
Compilar sem recalcular: `python relatorio/gerar_anexo_codigos.py` e
`latexmk -cd -pdf -interaction=nonstopmode -halt-on-error relatorio/relatorio.tex`.
Amarelo: `python relatorio/destacar_fechamento_final.py --original BASE_PR14.pdf`;
baseSHA-256bb830b940c9940b97066a420bf12f70790d1bc19aafb1a4f086416c08049ae88.
Recibo: `dados_revisao/destaques_fechamento_final.json`. Não executar a cadeia
completa apenas para editar o texto. Limitações acadêmicas não são ensaios físicos.

Os registros abaixo descrevem as etapas anteriores.


# Apresentação atual — template adaptado em30/11/2026

Capa institucional com os logotipos recebidos, Computer Modern12pt e identificação
atualizada. Organização própria preservada. Edição anterior:PDF126p; anexo de35arquivos/4136linhas
começava na página67. Duas fotos novas e três gráficos adicionais com fontes e
balanços auditáveis; nenhuma entrada de simulação alterada nesta rodada.
`ilustrar_revisao_visual.py` reproduz os gráficos e a vista do banco. Detalhes:
`docs/AJUSTE_EDITORIAL_VISUAL_2026-11-30.md`. Instruções antigas abaixo são histórico.

# Versão ativa — referência única em 30/11/2026

Cenário `maxeon1560_cfd_modificado_20261130`; resultados em
`entregas/integrado_maxeon1560_cfd_modificado`. Cd=0,47023473324,
Aref=5,014946338723832m²: média500 preliminar aceita para o escopo acadêmico,
sem afirmar convergência ou validação física. Deck mantido.

`anexo_codigos.tex` é gerado por `gerar_anexo_codigos.py`: códigos no próprio
PDF, conforme pedido mais recente. As proibições antigas abaixo são históricas.
Recalcular: `PYTHONPATH=src <python> scripts/recalcular_referencia_unica.py`.
Recompilar resultados arquivados: `PYTHON=<python> bash relatorio/compilar.sh`.
Não executar o solver CFD para recompilar. Evidências de integração de forças
em `dados_revisao/cfd_forcas_reintegradas` (corpo+painéis reproduzem o total).
Entrada de continuidade: `docs/REVISAO_INTEGRAL_2026-11-30.md`.

# Revisão integral de29–30/11/2026

Estado e entregáveis atuais: [passagem rápida](../docs/REVISAO_INTEGRAL_2026-11-30.md).
A revisão mantém seção própria de revisão bibliográfica, inclui metodologia e corrige
hipóteses, fronteiras, comparações e conclusões. Os registros de25/11 abaixo são históricos.

Os acréscimos reproduzem com `python relatorio/revisar_calculos.py` e
`python relatorio/revisar_viagem.py --cache relatorio/dados_revisao/clima`.
Depois da viagem, `python relatorio/apresentar_viagem.py` formata tabela e figura.
A segunda rotina usa os14 cachesERA5 comprimidos e não precisa acessar a rede.
Não executar a missão histórica como substituta da nova arquitetura.
Para a marcação: `python relatorio/gerar_entrega_revisada.py --original ORIGINAL.pdf
--revisado REVISADO.pdf --destino PASTA` (comando em uma linha). RequerPyMuPDF/ReportLab.

# Relatório Aurora Solar — revisão de 25/11/2026

O memorial utiliza frases da introdução/revisão/objetivos do Cuca, com atribuição e adaptação ao motorhome, e segue sua organização: Introdução com Objetivos,
Revisão bibliográfica por tema e Projeto técnico com especificações agrupadas por sistema,
análise de custo e simulações integradas à explicação. As análises térmicas abrem a seção,
a começar pelos freios. Não há listas itemizadas. Ao final estão a tabela de respostas dos 35 itens, conclusões,
referências. Não há listagens nem anexo de código no PDF, por instrução do usuário. Resultados e hipóteses pertencem ao motorhome deste projeto.

A capa usa os oito nomes e as grafias fornecidos pelo usuário, em `autores.tex`. O vídeo está
fora desta revisão por instrução expressa do usuário; `roteiro_video.md` é um artefato anterior.
A auditoria completa do PR do Fael está em [`../docs/AUDITORIA_PR9_REESCRITA.md`](../docs/AUDITORIA_PR9_REESCRITA.md).

| Arquivo | Função |
|---|---|
| `relatorio.tex`, `relatorio.pdf` | Fonte e PDF do memorial |
| `autores.tex` | Nomes fornecidos pelo usuário, isolados da estrutura do documento |
| `atualizar_tabelas.py` | Lê as saídas do cenário1560 e gera `valores_integrados.tex` e tabelas de massa, custo, cama e autonomia solar |
| `gerar_figuras.py` | Curvas, vistas cotadas e campos de freio da massa atual; copia campos térmicos que independem de massa/FV |
| `montagem_cad.py`, `renderizar_cad.py` | Montagem e renderizações de CAD; campos CFD arquivados quando o cache está disponível |
| `figura_cortina_i32.py` | Representação da cortina e balanço do ar-condicionado |
| `figuras/produtos/fontes.json` | Fonte, modelo e SHA-256 das fotografias oficiais |
| `valores_i19.tex`, `valores_i29.tex` | Resultados gerados pelos fechamentos de arrasto e viagem |
| `gerar_complementos_termicos.py` | Campo multidimensional do cabo e verificações adicionais do P7; saídas em `dados_termicos/` |
| `compilar.sh` | Regenera tabelas/figuras e compila o PDF |

## Compilação

Na raiz, com Python3.11 e dependências do projeto instaladas:

```bash
relatorio/compilar.sh
```

Requer TeX Live com português, `siunitx`, `latexmk`, `adjustbox`, `xurl`, TikZ e fontes Latin
Modern (`texlive-lang-portuguese`, `texlive-science`, `texlive-latex-extra`). A compilação
usa as saídas versionadas; não refaz CFD nem a busca longa da missão.

## Reprodução numérica da revisão

```bash
PYTHONPATH=src:scripts .venv/bin/python scripts/reexecutar_revisao_relatorio.py --executar
relatorio/compilar.sh
```

Essa execução usa `maxeon1560_independente`, incorpora a cama no inventário e repete dinâmica,
freios, consumos e as buscas da viagem. O arranjo1540 é histórico. A grade densa e o fechamentoI29
levam vários minutos; o script imprime a lista de comandos sem executar quando `--executar`
é omitido. Não roda CFD. Mudança de configuração durante a cadeia interrompe a execução.

Os resultados continuam condicionados às hipóteses descritas em cada item. A verificação dos
elementos da cama não comprova a ancoragem OEM, e a interfaceCCS2 permanece não demonstrada.
A auditoria do software e os manifestos conferem consistência computacional, sem substituir
validação física. O PDF deve ficar abaixo dos20 MB exigidos no enunciado.

O recibo efetivo desta revisão fica em
[`revisao_relatorio/execucao.json`](../entregas/integrado_maxeon1560/revisao_relatorio/execucao.json),
com logs e hashes. A busca fechou em 20,5 km/h, 18h, 214,8 dias (reservas 10/20%);
40/80 km/h sob o mesmo horário resultaram em 248,8/457,8 dias. O resultado é condicional.
O recibo anterior `execucao_pipeline.json` permanece histórico.

## Revisão enxuta e auditoria geral

A edição anterior de 85 páginas foi substituída por uma versão de 41 páginas, em fonte
12 pt, com simulações, gráficos, fotos e vistas CAD. O PDF ocupa cerca de 6,32 MB
(abaixo do limite de 20 MB). As listagens continuam no repositório e não entram no memorial.

A [auditoria do enunciado e de todos os PRs](../docs/AUDITORIA_ENUNCIADO_E_PRS.md)
confere #1/#2/#4/#5/#6/#8/#9, as issues e os 35 itens. Foram reincorporadas as recomendações
7–11 do P7 em tabelas curtas, corrigida a triagem legada de 35 A e acrescentado o campo T(x,y)
dos cabos. As limitações físicas e as exceções ao enunciado por instrução do usuário
são identificadas separadamente. Códigos e vídeo não são declarados entregues no PDF.

A revisão de leitura e as comparações adicionais estão em
[`REVISAO_LEITURA_E_COMPARACOES.md`](../docs/REVISAO_LEITURA_E_COMPARACOES.md).
`comparar_parametros.py` reproduz consumo por parâmetro, novos limiares CC e políticas
de dias parados; `dados_comparacoes/execucao.json` registra entradas e balanços.
O modelo da bateria é de dois nós; o campo espacial apresentado corresponde a cabos,
freios, cabine e perfis do radiador, sem inventar campo de células.

Os anexos originais de referência foram conferidos novamente: identidades e hashes
em `referencias_fornecidas.json`. O enunciado determina os requisitos, e o relatório
de Baratto et al. orienta a estrutura e a redação, sem transferir dados entre projetos.
A tabela de custos distingue aquisições/componentes da reserva mista de montagem;
o custo de materiais não é confundido com todo o investimento instalado.

### Complemento CFD recebido em 30/11/2026

`revisar_cfd_preliminar.py` audita offline os históricos, forceCoeffs, dicionários e trechos finais de logs em `dados_revisao/cfd_preliminar_2026-11-30/`, gerando tabela e figura. Não executa CFD nem muda o YAML: médias 0,405623/0,470235 sobre Aref=5,014946m² são preliminares não convergidas. A energia e a viagem continuam usando a configuração histórica. Ver `docs/INTEGRACAO_CFD_PRELIMINAR_2026-11-30.md`.

### Fechamento do enunciado — 30/11/2026

A revisão bibliográfica tem seção própria em `revisao_bibliografica.tex`.
A viagem foi reescrita como seção principal em `viagem_7000.tex`, com mapa,
formulação, busca, perfil, balanço e distinção7000/7511,3km. `explicar_missao.py`
reproduz mapa, gráfico da busca e `valores_missao_explicados.tex` a partir das
saídas existentes, sem executar nova missão ou CFD. A síntese35itens inclui
páginas com links ao memorial. As fontes primárias novas constam da bibliografia
e do catálogo. Ver `docs/FECHAMENTO_ENUNCIADO_2026-11-30.md`.

### Sensibilidade de arrasto na viagem — 30/11/2026
`/relatorio/sensibilizar_arrasto_viagem.py` repete I29 com CdA preliminar2,358m²
e metas−10/−20%, mantendo FV e demais parâmetros. Saídas versionadas:
`tabela_sensibilidade_arrasto.tex`, `valores_arrasto_missao.tex` e
`dados_revisao/sensibilidade_arrasto_viagem.json`. A compilação usa essas saídas;
a simulação não é refeita a cada PDF. Melhor local com nova CFD:22,4km/h e209,8dias,
sem substituir o nominal nem afirmar convergência ou melhoria geométrica comprovada.
