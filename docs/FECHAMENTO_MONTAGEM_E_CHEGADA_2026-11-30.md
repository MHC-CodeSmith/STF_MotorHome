> Estado vigente: [RETOMADA_FECHAMENTO_TEXTO_FINAL.md](RETOMADA_FECHAMENTO_TEXTO_FINAL.md).
> Rodada posterior àPR14:136p;40códigos,24excertos;agenda de lavanderia9–12h.
> ReexecuçãoERA5:7000km218,8dias;Chuí230,8dias. Os228,8dias abaixo são históricos.

# Fechamento adicional — montagem e chegada a Chuí

Estado: cálculos, PDF e pacote concluídos, conferidos e publicados na PR14 aberta. Worktree
`/tmp/stf-ci-repair`, branch `revisao/anotacoes-relatorio-20261130`, PR14.
Identidade MHC-CodeSmith. Não mesclar PR14 sem novo pedido; PR12/roteiro intactos.
Usuário exigiu fechar as três seleções e completar a viagem, sem inventar ensaio.

**Solução final (substitui os estudos intermediários):**
- Retenção: quatro SpanSet RL1804 LC1000/35 (4 m), dois allsafe Standard71206
  (1,2 m) e quatro KERL1000/511228. Limite próprio8kN, fabricante10kN.
  48casos/5g horizontais: pico6,804kN. ContraplacasS235200×100×8mm,
  doisM8classe8.8 por ponto;140,6MPa e interação dos parafusos0,533.
  Apoio estrutural especificado; sem depender de olhaisOEM desconhecidos.
- Ventilação: dois ebm4418N48V em paralelo, dutos200mm/2m,ΣK8,5,
  grelhas250×250mm≥60%livres, tela10Pa. Calor478,4W (444,4+18+16).
  Vazão necessária155,8m³/h; operação193,3/213,4m³/h a43,5/48V;
  ΔT8,1K no pior ponto. Curva de ficha−5Pa e afinidade identificadas.
  Fan16W contínuo já cabe no orçamentoCC:0,623<0,667kWh/d no banco.
  Habitação preservada7,228825kWh/d; massa detalhada25,55<26kg reservados.
- Inversor rebaixado25mm no geradorCAD e inventário:110mm até a viga,
  acesso100mm livre; nenhum contato no envelope. Massa4042,7826kg mantida;
  CGz diminui0,192mm. Deck/CFD preservados. Sem homologação/ensaio inventados.

**Viagem final:** `adotado_0_45`, ERA5 arquivado/14nós/passo5min,
portáteis0° ou45°N (45N se declinação−latitude>22,5°, sem previsão de nuvens).
Perfil horário dos serviços, jantar17h antes da partida; lavanderia semanal
12–15h; energia semanal preservada.22,4km/h,janela18–02h,≤8h/dia,
reservas10/20%,serviços repostos100%,interfaceCC0,38kW/η90%,sem rede elétrica.
**7000km217,850694dias;Chuí7511,282109km228,829861dias (04/02/2026).**
SOCmínserviços37,9316%,SOCfinal93,388%;335,325094hvolante;
0demanda não atendida;resíduo global1,384e−9kWh. Terreno plano/25°C/vento0
continuam hipóteses. Não afirmar garantia de viagem real ou qualquer clima.
Comparações:45Nfixa falha125,215dias/3662km;horizontal chega231,781dias;
calendário+carga média228,809dias. Esta última NÃO é o caso horário adotado.

**Fontes/reprodução:** `relatorio/dimensionar_montagem.py` lê
`dados_revisao/fechamento_montagem/entradas.json`; gera resultados/GLB/macros/figura.
`relatorio/fechar_viagem_chegada.py` gera resultados/4CSV/perfil/macros/figura;
usa dados arquivados e o replay em`revisar_viagem.py`. Fontes dos produtos citadas
no PDF. Códigos38arquivos/4579linhas no próprio anexo. PDF140p:
memórias p72,códigos p78. Compilar SOMENTE de forma dirigida:
```
PY=/tmp/tibira_review/review-venv/bin/python
$PY relatorio/dimensionar_montagem.py
$PY relatorio/fechar_viagem_chegada.py --cache-potencias /home/hipolito/artifacts/aurora_fechamento_montagem_viagem/pv_era5_cache_validacao.npz
$PY relatorio/gerar_anexo_codigos.py
latexmk -cd -pdf -interaction=nonstopmode -halt-on-error relatorio/relatorio.tex
```
Não rodar`compilar.sh`completo. Caches/fontes brutas/logs/estudos rejeitados só em
`/home/hipolito/artifacts/aurora_fechamento_montagem_viagem/`;não publicar manualFIAT17MB.

**Verificações:**311testes/8avisos externos do pvlib;Ruff aprovado;LaTeX0warnings,
0overfull/refs indefinidas;38SHA de códigos conferidos. Auditorias integradas e
desenvolvimento passaram somente leitura. Manifestos históricos mudam APENAS
hash do teste expandido;451+1535hashes de saída preservados, prova em
`docs/FECHAMENTO_MANIFESTOS_TESTES.json`. Não houve troca de hash de gerador
ou parâmetro para mascarar falta de recálculo. Cálculos novos são arquivos próprios.
Amarelo continua PR13→PR14 (378marcas textuais/5bordas de figura), texto idêntico
ao PDF limpo. ZIPOverleaf133arquivos/9.059.518bytes/38códigos compilado isoladamente:
140p idênticas,0warnings/anotações/entradas externas. CRC e SHA conferidos.
Fontes do pacote:commit58ac3266ce8cfe2ddb3df8a862c419666dfc6481.
Recibo:relatorio/dados_revisao/validacao_overleaf.json. Publicar na mesmaPR14,
não mesclar. Publicação anterior233fc40/CIverde;conferência final de síntese e conclusão
em58ac326,autoriaMHC-CodeSmith.
CI disparado no GitHub; conferir antes de qualquer merge.
Artefatos anteriores de131p são históricos.

Conferência final pedida pelo usuário: síntese dos serviços atualizada para o caso
adotado (37,9%/chegada), retirando a frase antiga “requer outra gestão”. Conclusão
relata as soluções; checklist69 sincronizado, sem seleções ainda pendentes.
Hipóteses de modelo e ausência de ensaio/homologação permanecem explícitas.
