# Aurora Solar: atendimento às anotações do grupo

Referência das páginas: `relatorio_v2_261130_222322.pdf`, conforme a transcrição
completa fornecida pelo usuário na conversa. A paginação muda nesta edição;
os destinos abaixo são seções/rótulos das fontes LaTeX. Revisão iniciada sobre main`6bdea39` (PR13). Fechamento mais recente sobre
main`11e8bfc`, apósPR14: [retomada](RETOMADA_FECHAMENTO_TEXTO_FINAL.md).
PR12/roteiro não alterados. Lavanderia9–12h:7000km218,8dias;Chuí230,8dias.
Apêndice40originais,24excertos com`...`, sem retirar os núcleos numéricos.
Os69pedidos abaixo continuam rastreados; hipóteses físicas são explicitadas,
sem apresentá-las como ensaios ou homologações.

## Decisões e conferências centrais

- A busca nominal e o executor geográfico usam reposição dos serviços até100%;
  as reservas10/20% são pisos de descarga. Não existem tabelas recalculadas com
  meta inferior nessa entrega. Fontes: `src/motorhome/reconciliacao.py`,
  `relatorio/revisar_viagem.py` e recibos da missão.
- 7000/22,4=312,50h ao volante; a conclusão agora usa a mesma macro do corpo.
- A operação final ERA5, com portáteis0°/45°N e rotina horária, chega a Chuí
  em230,8dias, com SOCmín37,9% e toda a demanda atendida. A política fixa45°N
  que parava em24/10/2025 é somente comparação rejeitada, com causa explicada.
- CFD/deck/cenário nominal preservados. O fechamento posterior recalculou a
  implantação do inversor, retenção, ventilação e operação da viagem; fontes
  e resultados em`FECHAMENTO_MONTAGEM_E_CHEGADA_2026-11-30.md`.

## Checklist de edição

| ID | Página original / pedido | Atendimento e destino |
| --- | --- | --- |
| 01 | 4: refazer introdução | Abertura reescrita: problema da disciplina, escolha da E-Ducato e pergunta energética; §1. |
| 02 | 4: conceito e referências | Solar no teto/portáteis e habitação apresentados; ligação explícita à §2. |
| 03 | 4: objetivos com excesso de métodos | Objetivos limitados à conversão, desempenho, térmica e viagem; contornos na §3. |
| 04 | 5: bibliografia humana | Cada referência ligada à decisão que sustenta; §2. |
| 05 | 5: IEA PVPS | Nome, função do programa e contribuição ao transporte solar explicados; §2.2. |
| 06 | 5: achado → decisão dos portáteis | Restrições de área/massa → ampliar captação nas paradas, com custo operacional; §2.2. |
| 07 | 6: critérios Maxeon | Potência/área, dimensões, massa e temperatura explicados juntos; §2.2. |
| 08 | 6: MPPT | Sigla aberta e função descrita em linguagem direta; §2.2. |
| 09 | 6: energia versus potência instantânea | Exemplo do limiar0,38kW e prioridade dos serviços; §2.2/instalação elétrica. |
| 10 | 6: títulos | Subtítulos Aerodinâmica, Motores e Térmica; §2.3. |
| 11 | 5: referências de motorhome/tabela1 | Exemplos condensados em duas frases; tabela repetitiva retirada. |
| 12 | 5: preservar conclusão bibliográfica | Mantida a avaliação do que o sol sustenta nesta conversão específica. |
| 13 | 7: contornos usados em tudo? | Alcance do ambiente comum e exceções térmicas, CFD e geografia explicitados; §3. |
| 14 | 7: preservar ordem de trabalho | Requisitos → restrições → alternativas → desempenho; hipótese diferenciada de fabricante. |
| 15 | 8: circuito hidráulico de quê? | Identificado circuito água-glicol motor/inversor e remissão ao item35; formulação comum. |
| 16 | 9: metodologia natural | Redação simplificada, preservando sequência física e verificações. |
| 17 | 10: OEM/PBT | Siglas abertas no início das especificações. |
| 18 | 11: justificar70/30 | Hipótese térmica dianteira; carga dinâmica nominal≈59%, distinção da repartição real e alcance conservador explicados. |
| 19 | 10: tabela de escolhas | Colunas Sistema/Escolha/Critério; alternativas retiradas desse quadro. |
| 20 | 10–11: pneus/cortes/estepe | Catálogo concentrado na tabela, ressalvas em nota curta; estepe junto da tara. |
| 21 | 12: publicado/calculado/assumido | Picos publicados, rotação de base calculada e relação/raio assumidos separados; motor. |
| 22 | 13: qual rendimento nominal? | Legenda fixa90% bateria–rodas; mapa ilustrativo separado, mesma política209,8→274,8dias. |
| 23 | 13: comparação Bosch/EMRAX | Bloco detalhado retirado das especificações; distinção pico/contínua/eficiência mantida. |
| 24 | 15: comparação de portáteis | Comparação concentrada na tabela; acessórios como hipótese explícita. |
| 25 | 16: compatibilidade/guarda/abertura | Conclusão curta no corpo; tensão/corrente e dimensões preservadas no apêndice técnico. |
| 26 | 16: retenção84kg | Quatro cintasLC1000/35, trilhos71206/KERL1000 e contraplacas especificados;48casos5g no apêndice, sem depender dos olhaisOEM. |
| 27 | 18:324/144 casos | Produtos cartesianos, níveis variados, entradas fixas e critérios de triagem descritos. |
| 28 | 18: recarga parado | Interface externa/hipótese operacional diferenciada da geração de teto para serviços em movimento. |
| 29 | 20: limiar e fronteiras |0,38kW na saída;0,422kW excedente na entrada a90%; perdas FV distintas; Figura de fluxos referida. |
| 30 | 20: prioridades | Demanda → reposição dos serviços até100% → excedente CC; bloqueios e reservas separados. |
| 31 | 21: tabela térmica | Bomba de referência documentada diferenciada de OEM preservado e geometrias/propriedades assumidas. |
| 32 | 21:145m³/h | Balanço inicial444W/145m³/h explicado; dimensionamento final soma18+16W, requer155,8m³/h e compara com a curva da rede. |
| 33 | 21: ventilador/dutos | Dois4418N e dutos200mm selecionados; curva versus perda de pressão, vazão mínima e consumo dimensionados. |
| 34 | 22: interior organizado | Quadro por sistema, dado de referência, critério/hipótese e massa. |
| 35 | 22–23: água/capacidades | Tabela de capacidades, estados iniciais e fluxos diários/lavagem; layout A identificado. |
| 36 | 24: tabela dimensional | Transferida ao apêndice técnico, com remissão. |
| 37 | 25:81 casos | Quatro entradas de três níveis, água conservada; distinção de envelopes e medições. |
| 38 | 25: chapas detalhadas | Decisão e alcance no corpo; caso crítico e inventário no apêndice. |
| 39 | 26: parede/UA | Camadas em série, caminhos em paralelo, áreas, vidros e pontes; transmissão distinta do ganho solar/ventilação. |
| 40 | 25–26: requadro/claraboia | Histórico detalhado retirado; configuração final sem claraboia e passagens vedadas mantidas. |
| 41 | 28: cassete | Definição de reservatório removível na tabela e legenda do layout. |
| 42 | 29: tabela13 | “Parcela”→“Tipo”; legenda sem “cama redimensionada”; gerador corrigido. |
| 43 | 26–28: cotas/histórico | Memórias no apêndice; layoutA mantido, inversor rebaixado25mm;100mm de serviço livres e10mm adicionais. |
| 44 | 28: cama | Conclusão e ressalvas no corpo; fórmulas/cargas/tabela no apêndice. |
| 45 | 29: CG/sensibilidade | Origem estimada do CG da tara no corpo; níveis e memória no apêndice. |
| 46 | 29: ajuste do inventário | Condensado; dupla contagem evitada e limites por eixo explicitados. |
| 47 | 29: CFD como relatório | Abertura pelo caso equipado,CdA2,358202m² e não convergência; sem diário. |
| 48 | 29–30: parâmetros/software | Tabela de entradas/unidades/contornos; equações mantidas; procedimento OpenFOAM em parágrafo próprio. |
| 49 | 31: leitura da tabela CFD | Configurações, média500, amplitude50 e residual orientados no texto. |
| 50 | 32: imagens/texto | Cada campo acompanhado de interpretação; pressão/velocidade próximos ao parágrafo correspondente. |
| 51 | 33: comparação Fiat | Raciocínio preservado, sem tratar0,31 como validação equivalente. |
| 52 | 30: reintegração de campos | Resumo da conferência da inclusão dos painéis; histórico nos dados da simulação. |
| 53 | 33: limitações | Um parágrafo físico/numérico;±10% identificado como hipótese de sensibilidade. |
| 54 | 37: serviços antes da autonomia |7,23kWh/dia na abertura das simulações e remissão à tabela de cargas; distinto de700W de tração. |
| 55 | 48:36 casos/conta da aceleração | Níveis variados e sequência torque→roda→aderência→resistências→integração explicados. |
| 56 | 48: gráfico0–100 | Curva completa até100km/h; trecho acima de90 tracejado e marcado como teórico. |
| 57 | 48: legenda da fórmula de consumo | Símbolos, unidades, termos físicos e conversão1/3600 definidos. |
| 58 | 49: gráfico−10% | Referência e−10%CdA no corpo, demais parâmetros fixos; varredura completa no apêndice. |
| 59 | 49: WLTP | Dados de ficha separados dos calculados; alcance da comparação explicitado. |
| 60 | 54: regra de recarga de cada resultado | Busca nominal e casos geográficos nomeados com alvo100%; nenhuma tabela com alvo inferior. |
| 61 | 54: busca do horário | Preservada e resumida; favorecimento da exposição dos portáteis explicado. |
| 62 | 55: derivação analítica | Resultado em uma frase no corpo; derivada e mínimo no apêndice. |
| 63 | 56: comparação22,4/40/80 | Tabela direta preservada com demais condições iguais. |
| 64 | 56: “seta da IA” | Travessão tipográfico das legendas do item29 substituído por dois-pontos; títulos institucionais e originais preservados. |
| 65 | 58: coluna Tempo | “Dia da chegada ou interrupção [dias]”; evento preservado e gerador ajustado. |
| 66 | 59: Final/não atingiu | Mesma distinção dia final versus marco7000; evento de encerramento explícito. |
| 67 | 59: por que interrompe? | Causa de parada da política rejeitada explicada sem atribuir à chuva; operação final recalculada chega a Chuí sem demanda não atendida. |
| 68 | 56/63: horas divergentes | Conclusão usa\MissaoVolante=312,50h;313h é arredondamento;209,8dias inclui espera. |
| 69 | Grifos sem comentário | Tratados como localizadores; argumentos válidos, figuras e ressalvas não retirados apenas por grifo. |

## Fechamento posterior solicitado pelo grupo

As três decisões foram detalhadas depois desta revisão:trilhos allsafe71206/KERL1000
com cintasLC1000 e contraplacas dimensionadas;par4418N e dutos200mm;
rebaixamento25mm do inversor com110mm até a viga e envelope100mm sem colisão.
A operação geográfica final usa0°/45°N por calendário e chega a Chuí.
Resultados e limites:docs/FECHAMENTO_MONTAGEM_E_CHEGADA_2026-11-30.md.
Capacidade comercial e verificação local não são homologação da carroceria.
CFD permanece preliminar;meta de recarga100% e PR12 preservados.
