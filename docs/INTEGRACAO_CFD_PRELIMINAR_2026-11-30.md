# Integração da CFD preliminar — 30/11/2026

Recebida da lane **Aceleração CFD no Hipólito**, sessão
`cd3935d2b3d0495f8cfb801cdf9b6491`, campanha local em
`/home/hipolito/stf-aero-review/entregas/comparacao_carrocerias_2026-11-27/prazo_8h_2026-11-29`.
Nenhum solver executado, arquivo da outra frente alterado ou publicação realizada.

## Conferido e incluído no relatório
- CSV versus saída original forceCoeffs: diferença de arredondamento <5,1e-9 em Cd.
  Médias das últimas500 e amplitude/média das últimas50 recalculadas.
- SIMPLEC,150upwind+650linearUpwind; somente as últimas500 da segunda etapa
  entram nas médias. Não são médias de tempo físico.
- Aref comum verificada nos controlDict:5,014946338723832m²;
  U22,222222m/s,rho1,1kg/m³. Sem/com painéis:
  Cd0,4056232132/0,47023473324; CdA2,03417864794/2,35820195380m²;
  incremento15,9289503%; amplitude0,6434515/1,3310254%.
- Resíduo inicial do primeiro corretor de pressão na última iteração:
  0,0034068996/0,003523827; Uy0,0049475312/0,0055319691.
  Valores conferidos nos logs (o segundo corretor tem outro residual).
  Ambos falham no conjunto de critérios; End e exit0 não são convergência.
- Sem independência de malha demonstrada, sem média URANS completa e sem
  validação física. Alongamento41% acima de1,35m inclui cabine, mas não isola
  causalidade no arrasto. Critérios numéricos não foram atribuídos ao professor.
- Seção19: texto, tabela e figura iterativa; tabela final35itens e quadro
  antes/depois atualizados. Figuras históricas identificadas como históricas.

## Decisão e próximo passo
A energia conserva Cd0,62487678 e A4,827840375264284m² (CdA≈3,017m²).
**Não substituir apenas Cd nem anunciar nova autonomia:** a geometria e a área
mudaram e os novos resultados continuam não aceitos. Futuro cenário exploratório
pode testar esses CdA com identificação explícita; não foi executado nesta rodada.
A propagação nominal a dinâmica/energia/I25/I27/I29 fica condicionada a um
substituto tecnicamente justificado, sem refazer a campanha nem exigir ensaios
físicos como pré-requisito da entrega acadêmica.

## Reprodução / preservação
`<python> relatorio/revisar_cfd_preliminar.py` (ambiente de revisão da nota principal).
Dados pequenos copiados em `relatorio/dados_revisao/cfd_preliminar_2026-11-30/`:
CSV, coefficient.dat, dicionários de ambas etapas, status, excertos finais de log,
hashes dos logs integrais e auditoria reproduzível. Não copiar campos/mesh grandes.
A entrega anterior está em `antes_cfd_preliminar_2026-11-30/` na pasta de artefatos.
