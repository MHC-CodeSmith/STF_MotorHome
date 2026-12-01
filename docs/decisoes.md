# Registro de decisões do projeto (ADR simplificado)

## Estado vigente — conciliação documental de 26/11/2026

**Decisão principal por área:** consultar a [síntese P1–P7](DECISOES_VIGENTES_P1_P7.md).
A [matriz das 61 decisões](MATRIZ_DECISOES_61.md) foi reconciliada com as evidências
atuais, preservando IDs, títulos, deliberações e hashes do registro original.

O cenário ativo é `maxeon1560_independente`, com cama reforçada, massa estimada
4042,782630 kg e piso CC **hipotético** de 0,38 kW. A arquitetura B e a independência
dos bancos permanecem; CCS2/alocação FV não foram demonstrados. I29 resulta em
214,755556 dias no líder da busca finita, não em missão física ou ótimo global.
Cabos de 185 mm² não foram liberados para pico contínuo no cofre; A/C com proteção
solar e requisitos UA/vazão continuam condicionais. Nenhuma aprovação final de
engenharia foi acrescentada; os pareceres acadêmicos incorporados são preservados.

Esta atualização usa YAML, resultados e recibos da revisão de 25/11; não modifica
entradas, modelos, cálculos ou PDF e não reexecuta simulações. Os registros datados
abaixo documentam a evolução: 1350/1540 Wp, massas, pisos CC e agendas anteriores
não descrevem o cenário atual. O [registro original](decisoes_motorhome_2026-10-28.md)
permanece byte a byte, inclusive deliberações aprovadas e ressalvas físicas.

## Histórico de decisões e execução

As perguntas e evidências necessárias ao marco inicial estão no [registro M0](REGISTRO_M0.md). São pendências para revisão; nenhuma resposta ou aprovação foi presumida.

| ID | Data | Decisão | Alternativas | Responsável | Itens impactados | Revisão |
|---|---|---|---|---|---|---|
| D000 | 21/10/2026 | Usar divisão P1–P7 do PDF mais recente; decisão operacional do grupo ainda a confirmar | Divisão mais antiga da conversa | Equipe | 1–35 | Pendente |
| D001 | a definir | Registro inicial sem veículo-base; proposta de trabalho posterior em D003 | Stella Vita (conceito), Fiat Ducato (CAD), Delica (CAD interior) | Equipe | 1–35 | Aprovação final pendente; desenvolver a proposta D003 |
| D002 | 23/10/2026 | Usar o exterior detalhado Ducato 2014/OpenX Assets 20261015 como geometria de trabalho, por instrução do usuário; bloco autoral fica restrito a teste de exportação. Sem reescala nem mistura automática com o interior Delica; conferir variante antes da integração física | Campers E-Ducato/Ducato do levantamento sem download recuperado; Delica para referência de interior; solar car MELVING22 para referência estrutural | Coordenação; P3 revisa | 16,17,19,31,32; interfaces de área/geometria | Arquivo efetivamente obtido; licença/atribuição e modificações registradas. Configuração global intacta; engenharia final pendente |
| D003 | 23/10/2026 | Adotar como proposta de arquitetura o Aurora Solar sobre E-Ducato MY25 L3H2 4250 kg, com tração BEV, motor OEM 205 kW/410 Nm, bateria 110 kWh nominal/98 kWh útil/400 V segundo ficha eslovaca de 20/03/2026. Solar e bateria alimentam a operação; sem motor a combustão ou gerador a combustível. SOC inicial 100% é hipótese de cenário explícita. Fonte e lacunas em `config/arquitetura_eletrica_proposta.yaml` | Conversão elétrica customizada do Ducato antigo e outras variantes E-Ducato; descartadas por ora para evitar misturar trem de força, massa e dimensões de versões diferentes | Coordenação; revisores P1/P2/P3/P4/P5 | 1–35 | Proposta fundamentada para desenvolver; curvas/mapas, geometria adaptada, massa e revisão humana ainda pendentes. Não altera o YAML aprovado |
| D004 | 24/10/2026 | Manter Cd dos três pilotos como exploratório; usar grade de hipóteses para estudar consumo e agendas. Separar maximização diária I27 (SOC final exatamente30%, dia completo) do menor tempo I29 (7000km,8h/dia,sem carga externa). Layout0.2 reduz reserva do banheiro após interferência visual; 81 raios são triagem, não validação de sólidos | Adotar Cd sem independência de malha; estender indevidamente8h a I27; tratar reserva retangular como encaixe comprovado | Coordenação; P3/P4/P5/P6 revisam | 13,17,19,21,22,25,26,27,29; interfaces geometria/energia/térmica/massa | Cenários condicionados e pendências explícitas; parâmetros globais aprovados intactos |
| D005 | 25/10/2026 | Desenvolver cabine equivalente condicionada a hipóteses explícitas e pneu Continental225/75R16C candidato. Rejeitar seleção automática do A/C2,2kW para carga nominal estimada2,52/2,65kW; comparar FJX7 nominal3kW sem alegar atendimento final. Gerar memorial PDF parcial | Promover temperaturas estimadas e pneu candidato a resultados OEM; tratar potência térmica como consumo elétrico | Coordenação; P1/P3/P5/P6 revisam | 2,11,13,17,18,24,25–29,31,32; ver INTERFACES_2026-10-25.md | Sem aprovação final; YAML global intacto |
| D006 | 25/10/2026 | Ampliar cobertura fixa para1540W e modelar extensão estacionada2890W como alternativa condicionada à carga de teto. Equipar interior com CAD autoral e dimensões documentadas; cama longitudinal elevada e HVAC sob cama | Manter900W e blocos; aceitar montagem empilhada171kg sem conferir150/200kg e pontos OEM | Coordenação; P1/P2/P3/P5/P6 revisam | 8,9,11,13,17,18,19,24–29,31,32 | Fontes e testes registrados; não homologa montagem, energia na tração ou massa completa |
| D007 | 25/10/2026 | Incluir envelopes estimados do trem de força e componentes documentados de serviços no CAD, sem duplicar massa OEM; banco51,2V200Ah/10,24kWh, BMS NG e inversor48/5000. Substituir induçãoCVI1350EMEA50Hz por IE3TP220V60Hz2000W do manual2025; bancada contínua para portátil | Tratar geometria ilustrativa como CAD OEM; usar apenas100Ah apesar de mínimo200Ah no manual; misturar1500W127V com2000W220V; conservar fogão50Hz | Coordenação; P1/P2/P3/P4/P5/P6/P7 revisam | 6,7,9,10,11,13,17,18,23,24–29,30,32,34,35 | Proposta de integração, com fontes/código/STEP/QA; ainda sem circuito, estrutura ou térmica final aprovados. YAML global intacto |

## D008 — 26/10/2026: métodos I30/I35 com hipóteses separadas

Adicionar cabo polar feixe/isolamento/R(T) e radiador cruzado conservativo; configurações propostas próprias. RADOX120/150mm² são candidatos de estudo, não substituição do chicoteOEM. Dois120mm² paralelos precisam divisão de corrente/resfriamento independentes. Não selecionar radiador/bomba a partir de UA/vazões arbitrários. Não alterar parâmetros globais/massa OEM. Interfaces P2/P4/P7: corrente RMS, mapa de perdas, materiais/UA/curvas ainda pendentes. [Evidências](CABOS_E_RADIADOR_2D.md).

## D009 — 26/10/2026: I33 em pistas anulares ventiladas simplificadas

Condução r–z transiente própria e proposta separada`freios_proposta.yaml`.
Brembo09.D018.11 apenas referência300×32mm; compatibilidadeMY25 não afirmada.
Material de artigo ferroviário tabela2 como hipótese rastreável, não fabricante.
Sem regeneração no caso nominal, mas inércias omitidas: não declarar limite superior
completo. Não duplicar massa de freios já na tara OEM. Interfaces P1/P4/P3:
centro de gravidade/distribuição, inércias e geometria física pendentes.
[Método/resultados/convergências](FREIOS_2D.md). Global intacto, aprovação pendente.

## D010 — 26/10/2026: I34/I35, limite de90km/h e alternativa solar no solo

AdicionarECM/térmica de bateria com entradas hipotéticas explícitas e curva
Bosch publicada para ponto hidráulico de circuito assumido. Preservar limitador
90km/h específico4250kg da fichaSKp3; I28 não promete0–100 eI33 segue ensaio
docente. Recalcular balanço do teto atual: habitação/perdas deixam déficit.
Alternativa4×EcoFlow400W no solo +MPPT dedicado, com bolsas verticais CAD;
substitui alternativa pesada, sem somar ambas no viewer. Sem interfaceHV
comprovada ou agenda atual ótima. Interfaces P1–P7 registradas em
[FECHAMENTO_TERMICO_E_MISSAO.md](FECHAMENTO_TERMICO_E_MISSAO.md).
YAMLglobal preservado;35itens não foram aprovados.

## D011 — 26/10/2026: mecânica retida, pneu comparativo e BOM incompleta

Confirmar arquitetura elétrica/suspensão/direção em fonteFiatUK primária,
sem transplantar dados elétricos contraditórios ou placa de outra variante.
Camper0451473/Cr por rótulo é alternativa, não mudança silenciosa do A/S.
Preservar lubrificaçãoOEM e registrar óleo/volume/intervalo desconhecidos.
IniciarBOM27linhas com preços ausentes null; R$439 é referência públicaIE3TP,
não orçamento final instalado/com impostos. Todos35itens têm trabalho em curso,
nenhum aprovado. Fontes/escopo em[MECANICA_ROLAMENTO_E_CUSTOS.md](MECANICA_ROLAMENTO_E_CUSTOS.md).

## D012 — 27/10/2026: agendas com portátil e bancos separados

Adicionar modelo diário com montagem/recolhimento e duas baterias; sem somar
capacidades. Comparar transferênciazero com interfaceHV2kW/90% hipotética,
somente parado. Serviços80→80%/reserva20% e tempos30min são hipóteses de operação,
não mudança do componente ou aprovação OEM. Tração I27 termina30% exatamente;
8h/dia aplica-se só aI29. Política repetida7000km/202dias é limite superior
condicionado, não ótimo global. Exportar potência nas rodas; eixo motor null
até obter perdas reais. YAMLglobal preservado; suplemento separado e revisão
humana pendente. [Método/limites/interfaces](AGENDA_PORTATIL_2026-10-27.md).

## D013 — 27/10/2026: solar12/48V e despachoAC discretos

Separar0,658097kWh/dia do PV12V, sem creditar à missão48V/HV até demonstrar rota
elétrica. Adicionar EVSE candidatoNRGkick16A50/60Hz, sem afirmar aceitação do
OBCMY25 em monofásico60Hz, seleção/aprovação ou mudança da BOM final.
Correntes0/6/8/10A por30min, perfisAC/DC, perdas por conversão e limites
compartilhados produzem I27condicionado344,767978km e construçãoI29de276dias,
não ótimo global ou previsão da rota. Fonte primária conferida e catalogada;
PDF no cache externo. Preservar entrega anterior e parâmetros globais.
[Evidências e limitações](INTERFACE_CARGA_2026-10-27.md); revisão humana pendente.

## D014 —28/10/2026: rota real, limites aproximados e calendário

Por instrução do usuário, avançar com vias reais e velocidades aproximadas.
Corredor costeiroOSRM7511,282km por21pontos; manter marco7000km sem reescalar.
Usar DEM5km e dois cenários solares por local/data: céu limpo eERA5histórico,
partida21/06/2025. Comparar tetos60/80/90km/h com perfil da via e limitador90.
Cauda meteorológica indisponível descartada e declarada; nada de inventar clima.
Política com duas baterias e8h/calendário, interfaceOEM ainda hipótese. Documentar
tanto chegadas em céu limpo quanto falhas por reserva com nuvens; não promover
a política a ótimo global nem ao veículo validado. Revisão35atualizada após
executar/reabrir os resultados. [Evidências](ROTA_REAL_2026-10-28.md).


## Conciliação pós-DEC061 — 09/11/2026

O usuário autorizou execução técnica provisória e preservação das61decisões. O registro não estava no repositório nem no remoto; foi localizado em `/home/mhc/Downloads/decisoes_motorhome_61.md` e incorporado byte a byte em `docs/decisoes_motorhome_2026-10-28.md` (SHA256 `1e082c4961a57b865f008fa1daadd37e696bdb060f22c922596715096c793969`,298721bytes). O arquivo original permanece inalterado.

`config/parametros_globais.yaml` foi migrado do scaffold0.0.0 para1.0.0-pos-DEC061, com registros por parâmetro e proveniência. O estado anterior é recuperável no commit `2ef84f67c3aa820633b0565e92c0a23ea810302b`; não é substituído no histórico. Alteração deliberada afeta os35itens: arquiteturaB, independência dos bancos,220V60Hz, consumo diário simplificado,100%SOC inicial nos dois bancos da missão,7000kmplano, equipamentos e seleções provisórias.

`config/servicos_proposta.yaml` é agora explicitamente histórico e não descreve caminho via banco auxiliar como proposta vigente. Os runners antigos de interface/agenda/rota/viagem exigem `--historico`; o novo runner lê exclusivamente parâmetros compartilhados da fonte canônica. Os resultados anteriores não tiveram seus hashes ou números reescritos. Modelo de freios foi estendido para receber potência de atrito já descontadas resistências e recuperação, preservando a API anterior. A conferência atual está em `docs/INTEGRACAO_POS_DEC061.md`; nenhuma aprovação humana foi acrescentada.


## Execução técnica02 — revisão1.1.0,09/11/2026

DEC001–061 preservadas. Sob DEC061, layoutA provisório, massa3973.0255kg estimada, inventário/CG/eixos hipotéticos, FEMtrilhos, CFDcabine3D, grade1008missões, auxiliares de tração700W e sensibilidade0/300/700/1500W. Fontes/limites e reprodução em `EXECUCAO_TECNICA02.md`. Não altera deliberações;0aprovações finais. Baseline29defc4 preservado, executor conciliar antigo bloqueia revisão1.1 para impedir atualização indevida de evidências históricas.

### 10/11/2026 — parâmetros de despachoI25 e cronologia hídrica

Sem alterar DEC001–061: adicionadas hipóteses `development.daily_dispatch` e `development.water_chronology` na fonte única1.1.0-execucao02. Registram grade/contornos para o despachoI25 só com solar do próprio dia e detalhamento hídrico das melhores missões. Corrigida omissão dos700W de auxiliares de tração em32replays;grade1008 já correta. Fontes/métodos/limites e comandos em `EXECUCAO_TECNICA02.md`;hardwareDC/proteções continua não demonstrado. Nenhuma escolha final ou alteração da meta1540Wp.

### 10/11/2026 — proteções, fixações, orientação do inversor e camadasCFD

Sem alterar registroDEC001–061: fonte única recebe electrical_detail,mounting_detail,installation_routes,aero_layer_retry e4fontesprimárias. Corrigida orientação vertical do inversorA e posição para evitarHVAC;CG/eixos/freios reexecutados. Massa total não mudou. 324DC/144faltas/256simultaneidades/648grupos de fixação calculados;limitesSOCnull,apoioOEM/I²t e hardware não demonstrados. DependênciaUS5000–Victron deGX/CAN-BMS/DVCC registradaA04/A15,sem inclusãoautomática de central. Tentativas3malhas+retryfino comcamadas rejeitadas;Cd anterior não promovido. Detalhes em EXECUCAO_TECNICA02 ePROTECOES_SERVICOS_MODELO. Configuração elétrica antiga recebe indicação histórica e executores exigem--historico.

### 10/11/2026 — alternativa compatível à dependênciaGX

DEC061 autoriza selecionar provisoriamente MultiPlus-II GX48/5000/70-50:GX/visor/BMS-CAN já incorporados ao produto comercial,semcentral própria ou gatewayexterno,conformeDEC056. Modelo regular eInverterSmart permanecem comparadores;sem alegar hardwareconfigurado/ensaiado. Fonte oficialmulti_gx adicionada:220V/60Hzconfiguráveis,31kg565×323×148mm,4000/3700W,18Wvazio. Fonte única/BOM/CAD atualizados,+1kg(massa3974,02553kg). Reexecutados modelos dependentes,incluindo grade1008;as61decisõesoriginais permanecem intactas. CabosCANtipoA/DVCC/firmware/atuadores devem ser conferidos;limiaresSOC continuamnull.

### 10/11/2026 — BOM coerente e preços por moeda

LinhaMPPT corrigida de"modelo não selecionado"para150/60-Tr provisório,1unidade/3kg jánareserva. ListaVictron2026Q2,semVAT,documentaPMP482506000GX1093USD/SCC115060211393USD. Não confundirUSD1486com orçamento instaladoBRL;veículoEUR50990 e cooktopBRL439histórico permanecem separados. Nenhum câmbio/tributo/frete inventado. EnvelopeCAD usa manualGX,divergência milimétrica da tabela de preços registrada antesde congelamento.

### 10/11/2026 — revisão elétrica FreshWell2018

Fontefreshwell_manual_2018 adicionada comhash/página/revisão/espelho. ManualFW3000admite220–240V50/60Hz;seleção provisória dessa revisão substitui bloqueio genérico220V,sem confirmarSKU/placa ou suficiência33°C. Corrente nominal60Hz6.2A usada na triagem1364VA,pf1estimado;4.3Adeoutrarevisão não misturado.72casos térmicos/12elétricos e256combinaçõesP2 reexecutados;energia diária3kWh permanece hipóteseDEC046,massa21kginalterada. Fusível5Amanual versus6.2A nominal exigecoordenação;nenhuma proteção foi liberada. OriginaisDEC001–061 intactos.


### 10/11/2026 — interfaces espaciais e chapas de comparação

Sem alterarDEC001–061,fonte única recebe development.mounting_redesign:378alternativas,216casos por geometria,18seleções de interfaces locais e9FEM3D de tiras. Critérios/limites emPROTECOES_SERVICOS_MODELO.md. Chapa55,7511kg brutos permanece cenário separado;adição integral4029,77663kg,margemPBT220,22337kg. Substituição líquida/apoiosOEM não demonstrados,portanto baseline3974,02553kg inalterado. LimiaresSOC e interfaceDC continuam não demonstrados;nenhum item humano aprovado.


### 10/11/2026 — alternativaMaxeon1540Wp documentada

Fonte primária indexada e ficha original espelhada544454revA/2022 conferida,registradasources.maxeon3_2022. Development.roof_maxeon_comparison compara2×380+2×390Wp e72cenáriosMPPT. A11prefere provisoriamente esta alternativa para futura integração,sem alterar cenário-base1350Wp/massa/MPPT150-60. Envelope de teto ainda estimado e alternativa exigeclasse250V;compartilhamento não validado. DEC001–061 preservadas.

### 10/11/2026 — revisão1.1.1-execucao1540 e integraçãoP1–P7

Fonte única conservaDEC001–061 e adiciona sobreposição nomeadaMaxeon1540/rastreadores independentes como comparadorDEC054. Cadeia congelada executaCAD/massas/CG/eixos/dinâmica/freios/energia/MILP/grade/água/BOM/sensibilidades/buffer/prioridades e bancos24/48. Arquivosresolvidos são saídas derivadas,snapshotshashados não segundafonte de edição. Água inicial100L agora85tanque+15boiler,corrigindoCGsem massaextra. Planovertical do inversor substitui grupo local sem orientação;Tet10 resolve refinamento de deslocamento sem relaxar2%. CFDequipado3malhas convergem solver mas não independência;limiteCd0,72 é hipótese de sensibilidade,não dadoOEM. Materiais/dados ausentes continuam marcados.

NovofontePylonUSSeries2024declara<2000A/1ms;triagem entregue não substitui curto prospectivo pré-BMS/I²tfusível. Lista primária250/60USD465fecha subtotalUSD1951do cenário,sem custo instaladoBRL. Prioridades72casos são orçamento previsto,não patamaresSOC selecionados;CAD2/3/4/5módulos e suporte inteiro executados. Nenhum buffer/montagemHV/centralprópria foi instalado ou aprovado. Bloqueios específicos e16escolhasfinais preservados. Não há aprovação humana inferida ou missãofisicamente demonstrada.


### 11/11/2026 — capacidade HVAC e conflito de ficha oficial

Executado novamente `scripts/comparar_hvac_revisoes.py`: 72 cenários térmicos, 12 elétricos e comparação direta com quatro declarações de capacidade. A página oficial Dometic do FreshWell SKU 9105306675 expõe headline 2700 W/9200 BTU/h e campo estruturado ISO5151 de 1758, com valor adjacente 5998.54 BTU/h; a leitura da unidade do campo estruturado é inferida por conversão e o conflito fica sem resolução. Para as demandas modeladas 2515.90/2645.90 W (1/2 ocupantes), as margens são +184.10/+54.10 W se 2700 W, ou −757.90/−887.90 W se 1758 W. Nenhuma dessas declarações demonstra capacidade nas condições 33/25 °C. FreshJet FJX7 3000 SKU 9600050994 foi adicionado somente como comparador rooftop: 3000 W ISO5151, 36.8 kg e 1090×700 mm; requer revisão de layout, teto, massa e capacidade na condição. Fontes no catálogo CSV e resultados em `entregas/desenvolvimento_2026-11-09/hvac_revisao/comparacao_capacidade_documentada.csv` e `resumo.json`. Parâmetros canônicos e decisões DEC-001–061 não foram alterados; FreshWell não foi substituído. Perguntas acadêmicas para resolver critérios de evidência estão em `docs/PERGUNTAS_PARA_PROFESSOR.md`.


### 11/11/2026 — refinamento local adicional de I29

Sem alterar DEC-001–061, `scripts/otimizar_janela_missao.py --refino-extra` avaliou 286 pontos locais (partida em passos de0,1h e velocidade0,1km/h), mais6sensibilidades auxiliares na política selecionada, em torno dos melhores pontos anteriores para auxiliares de tração700W. A malha temporal permanece15min e a busca só cobre a vizinhança de cada candidato. O caso de reservas10/20% selecionou17,9h/20,7km/h e242,802083dias; reservas20/30% selecionou17,9h/20,0km/h e244,802083dias. As durações não melhoraram frente à busca densa; mudanças de partida/velocidade pertencem ao mesmo resultado dentro da resolução temporal. Resíduos máximos nos melhores pontos cerca de1,21e-9kWh. Saída em `entregas/integrado_maxeon1540/otimizacao_janela_missao_refino_extra/`; interfaceDC continua hipotética, resultado não prova ótimo global ou missão física.


## 25/11/2026 — reescrita e correção da cama (PR #9)

A verificação anterior (`0d3af7e`) retornava `aprovado=false`: a flecha da longarina
excedia L/300. A revisão inclui peso dos postes, carga concentrada sobre a longarina e
flecha do estrado com peso próprio. O pré-dimensionamento passa a usar estrado de
30 mm, quadro 50×50×3 mm e postes 45×45×4 mm; os postes resistem ao caso de 5 g
sem depender da amarração à parede. Os parafusos M8 são verificados apenas no aço;
a chapa de base, soldas e ancoragem na carroceria não recebem aprovação física.

O cenário ativo `maxeon1560_independente` incorpora o quadro e os postes e substitui
a reserva de 12 kg da estrutura da cama (evita dupla contagem). Acréscimo líquido: 66.257102 kg;
massa nominal: 4042.782630 kg. A configuração e a geometria do estrado são atualizadas
explicitamente, com reexecução de massa/CG, dinâmica, freios e energia (I17–I29/I33).
O cenário 1540 permanece histórico. As chapas gerais de 33,1 kg do I15 continuam
como envelope adicional porque a substituição das reservas não é conhecida.


## REV-2026-11-30 — revisão integral do memorial autorizada pelo usuário

Aplicar as correções e comparações do plano consolidado, com PDF limpo, destaques
amarelos e quadro antes/depois. Preservar YAML, massa nominal e resultados históricos;
saídas corrigidas próprias em `relatorio/dados_revisao/`. Corrigir momentos da montagem
final e critério frio do radiador; comparação solar usa orientação comum45°N. Acrescentar
I27 solar e I29 geográfica com dadosERA5/cache, sem duplicar a nova campanhaCFD.
Usar referências comerciais para fundamentar conceitos, sem atribuir dados alheios
aoOEM ou exigir ensaio físico nesta entrega acadêmica. Não selecionar silenciosamente
lavanderia ou interfaceHV incompatíveis. Ver `REVISAO_INTEGRAL_2026-11-30.md`.

##30/11/2026 — referência única e códigos por pedido explícito do usuário
Novo cenário maxeon1560_cfd_modificado_20261130:Cd0.47023473324,Aref5.014946338723832,
CdA2.35820195380m²; média iterativa500 ainda não convergida. ±10%Cd é hipótese de
sensibilidade, não incerteza. Histórico1560 preservado; massa/FV/conversão inalterados.
Reexecutar dependentes e usar os mesmos resultados no texto/figuras/conclusão.
Código passa ao anexo do PDF; deck mantido em posição. Sem inventar aprovação física.
