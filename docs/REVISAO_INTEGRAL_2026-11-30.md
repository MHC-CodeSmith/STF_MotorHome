> **Autorização adicional30/11:** usuário pediu aceitar/mesclar o PR11 e os links
> da main. Correção Ruff e anexo atualizados; consultar o estado final no PR11.
> Registros de "sem merge" abaixo são anteriores a esse pedido.

> **Publicação autorizada e concluída30/11:** branch `revisao/relatorio-final-20261130`,
> commit da revisão4fc482e, [PR11](https://github.com/MHC-CodeSmith/STF_MotorHome/pull/11).
> PDF126p, fontes, resultados, destaques e antes/depois publicados; sem merge em main.
> Registros anteriores de proibição de push/ausência de publicação são históricos.

> **Edição atual após ajuste visual:**126p, fonte Computer Modern12pt e capa do
> template enviado por texto. Novos nomes completos e NUSP corrigidos; nota e
> referência ao outro relatório removidas. Duas fotos oficiais, três gráficos e
> banco na montagem. Ver `AJUSTE_EDITORIAL_VISUAL_2026-11-30.md`.
> Anexo começa PDF67;35arquivos/4131linhas inalterados. Contagens122p abaixo
> descrevem a edição anterior, preservada na entrega/antes_ajuste_visual_2026-11-30.
> Parâmetros/resultados mantidos; sem nova simulação nem publicação.

# Continuidade — relatório Aurora Solar, 30/11/2026

**Estado: concluído.** Revisão integral, recálculos, PDF com códigos, destaques e
quadro antes/depois finalizados. Nenhuma publicação/commit/push nesta frente.

## Onde está
- Worktree: `/tmp/tibira_review/STF_MotorHome`; base `371dfe22a54ca0fcb125492a68b55a4263ae77e3`.
- Entrega: `/home/hipolito/artifacts/aurora_revisao_integral_2026-11-29/`.
- PDFs: `Aurora_Solar_Revisado.pdf` (122p, 7.109.025bytes), versão amarela
  (18.334.090bytes) e `Aurora_Solar_Antes_e_Depois.pdf` (4p).
- `fontes_revisadas/` e `Aurora_Solar_Fontes_e_Calculos.zip`: fonte completa atual.
- LaTeX: `relatorio/relatorio.tex`; novos `aerodinamica.tex`,
  `fundamentacao_matematica.tex`, `viagem_7000.tex`, `anexo_codigos.tex`.
- Prévia/log TeX: entrega/`previsao/`; auditorias: `relatorio/dados_revisao/`.

## Decisões e resultados
- Usuário exigiu códigos no PDF:35arquivos/4131linhas, anexo começa PDF64.
  Proibição anterior revogada. Oito autores e posição correta do deck preservados.
- Dia prescrito21/06/SãoCarlos permanece; viagem inclui comparação geográfica.
- Cenário único: `maxeon1560_cfd_modificado_20261130`; saída
  `entregas/integrado_maxeon1560_cfd_modificado`.
- Cd0,47023473324; Aref5,014946338723832m²; CdA2,35820195380m².
  Média500, aceita pelo usuário como estimativa acadêmica preliminar; ambos os
  casos falham resíduos. Não afirmar convergência/validação nem abrir campanha nova.
- Suspeita de monitor parcial DESCARTADA: dicionário seleciona(aurora|pv).*.
  Reintegração8500:corpo0,44463399+pv0,024477305=total0,46911129,
  igual ao monitor. Não substituir média500 pelo último campo. Evidência em
  `dados_revisao/cfd_forcas_reintegradas`; campos8500 geram figuras novas.
- Massa4042,78263kg; CGz0,950961765m; eixos1997,122/2045,660kg.
- I26:4,68/2,83km/kWh a40/80km/h. I27solar385,0km a30,8km/h,
  SOCfinal30%, política fixa declarada. Freios sem regen:pico300,74°C.
- I29:2784+294casos;22,4km/h, janela18–02h,209,77778dias/7000km;
  312,5h ao volante; sem rede. Geo claro144,8d/7000 e153,8d/Chuí7511,3km.
  ERA5:falha da política aos125,2d/3662km por serviços, não chegada.
- Forças, potências, freios r-z, I25/I26/I27/I28/I29, sensibilidades e envelopes
  eixos/aderência/subida reexecutados. BOM, deck e dados invariantes reaproveitados
  com origem explícita em `indice_relatorio_atual.json`.
- Referências Fiat0,31(2006), Cuca atribuído, apostila por equações e fotos reais
  Pylontech/Splendide acrescentadas. Sem inventar homologação ou ensaio físico.

## Verificação e reprodução
-305testes passaram;8avisos de depreciação pvlib; sem avisos TeX/refs indefinidas.
  Balanços:missão1,84e−9kWh; geográficos3,84e−9kWh; freios2,39e−9J.
- Python: `/tmp/tibira_review/review-venv/bin/python`.
  `PYTHONPATH=src:scripts <python> -m pytest -q`.
- Recalcular: `PYTHONPATH=src <python> scripts/recalcular_referencia_unica.py`;
  os cinco envelopes extras têm scripts próprios (logs/recibos na saída atual).
- Recompilar dados existentes: `PYTHON=<python> bash relatorio/compilar.sh`.
  Viagem geográfica usa cacheERA5: `relatorio/revisar_viagem.py --cache
  relatorio/dados_revisao/clima`. Não requer nova CFD.
- YAML SHA762e0fd47adc68fc21d42fb7efb8bfd97bbadbcaeead359508844d432d27e048.
  Snapshot histórico preservado SHA455077ebe46b44dbb290ea1449a76a72e0f9354de82d8efb0abdd261300c99d7.

## Limites do estudo / próximos passos do grupo
Não há execução pendente desta revisão. InterfaceCC0,38kW idealizada, seleção
RV da lavanderia, acesso de manutenção15mm e limites/ancoragens OEM continuam
condições explícitas de integração, sem impedir a conclusão acadêmica. Vídeo
fora do escopo. A outra frente informou PR10 atualizado; nenhuma mudança desta
frente foi publicada. Histórico anterior em `HISTORICO_REVISAO_2026-11-30.md`.
