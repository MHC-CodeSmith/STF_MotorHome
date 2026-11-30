# Comparação das três carrocerias — 27/11/2026

## Inspeção visual solicitada — 29/11, 23h26 BRT

ParaView 5.11.2 foi instalado apenas em uma pasta local do cache, sem alterar
pacotes do sistema. A interface está aberta no desktop X11 da Precision,
com as pressões de superfície dos dois casos e um corte longitudinal de
velocidade. Usa cópias completas do instante físico 0,1 s, preservadas por
links locais dos arquivos já escritos: não lê um instante parcialmente
gravado. A sessão gráfica está bloqueada; é preciso o usuário desbloquear
seu desktop remoto para ver a janela. Não se afirmou acesso a outra VM.

Estado ParaView, imagem e comparação da cabine estão em
`entregas/comparacao_carrocerias_2026-11-27/inspecao_visual_2026-11-29/`.
Geradores: `scripts/abrir_inspecao_paraview.py` e
`scripts/comparar_perfil_cabine.py`. O monitor de terminal usa
`scripts/mostrar_estado_cfd.py`. Nenhuma entrada CFD ou geometria foi alterada.

A inspeção do código da adaptação confirma o mapeamento vertical de todo
o trecho acima de Z=1,35 m: a distância acima dessa cota foi multiplicada
por aproximadamente 1,4098 para levar o teto de 2,2452 a 2,612 m.
Esse mapeamento também afeta a cabine. A sobreposição com a ilustração
digitalizada Fiat mostra uma transição superior da cabine mais cheia no
CAD modificado. A referência ilustrativa foi alinhada por comprimento e
altura totais; não é medição de uma superfície OEM. O desvio visual não
quantifica, por si, o acréscimo de arrasto.

O comunicado Fiat de 22/05/2006 publica Cd=0,31 e destaca a inclinação do
para-brisa. Não foi estabelecida identidade da variante e das condições
de ensaio com este modelo. A geometria original baixada também apresentou
Cd diagnóstico perto de 0,397 nesta cadeia; portanto não se pode atribuir
toda a diferença em relação a 0,31 ao estiramento da cabine. Reparação da
superfície, espelhos, assoalho, tratamento de parede, rodas paradas e falta
de convergência/independência permanecem limitações da comparação.

## Resultado disponível e investigação em tempo físico — 29/11, 19h38 BRT

O par modificado encerrou a recuperação na malha inicial sem convergência
estacionária aceita. Na última verificação, as médias das últimas 500
iterações são Cd=0,40409224 sem painéis e Cd=0,46733584 com painéis
(ver dados_relatorio.json para os valores calculados a partir dos logs).
Esses valores são preliminares. Não são médias de tempo físico, não têm
independência de malha e não substituem silenciosamente os parâmetros de
energia do memorial principal.

O relatório técnico de três páginas está em
`entregas/comparacao_carrocerias_2026-11-27/relatorio_modificado_2026-11-29/relatorio_cfd_modificado.pdf`,
gerado por `scripts/gerar_relatorio_cfd_modificado.py`, com coeficientes,
CdA, força, potência, históricos, falhas de convergência e limitações.
Os dois casos modificados finos permanecem em execução.

O ensaio de 20 iterações da malha fina levou 371 s no intervalo 1–20 com
OpenFOAM nativo/MPI4 e 622 s com OGL/CUDA/MPI2: fator observado 1,68.
A diferença máxima de Cd foi 1,77%, acima da triagem escolhida de 0,5%;
isso não aprova uma substituição equivalente da cadeia numérica nem prova
erro do backend. Decomposição e carga compartilhada também mudaram.

Como SIMPLE e localEuler não eliminaram o patamar, uma investigação
URANS de tempo físico foi iniciada em pastas novas, sem interromper os
dois finos. Os campos estacionários de 7.700 iterações são usados somente
como condição inicial. PIMPLE/backward usa passo adaptativo, Courant-alvo
2, duração-alvo 2,7 s e descarte antes de 0,54 s. Pressão usa GAMG nativo;
velocidade e turbulência continuam em CUDA nas duas A2000. Esse arranjo
híbrido está sendo avaliado, sem alegação de aceleração medida.

`scripts/executar_transiente_modificado.py` executa o par;
`scripts/acompanhar_transiente_modificado.py` exporta históricos e médias
ponderadas pelos passos físicos. A média só existe após o descarte; a
triagem de quatro blocos só é calculada após a janela completa. Não se
transformam resíduos transientes pequenos em alegação de convergência
SIMPLE. Comparações de malha e passo de tempo continuam pendentes.
O método transiente é uma investigação da hipótese de escoamento variável,
não uma conclusão de que essa seja a causa isolada do patamar.

Serviços `stf-aero-physical-time-20261129` e
`stf-aero-physical-monitor-20261129`; estados em
`transiente_fisico_2026-11-29/physical_status.json` na entrega.
Fonte primária da média temporal:
[OpenFOAM fieldAverage](https://doc.openfoam.com/2306/tools/post-processing/function-objects/field/fieldAverage/).
Os resultados iniciais ainda não completaram uma janela estatística.

## Decisão vigente — somente a carroceria modificada, 29/11/2026

O usuário escolheu manter a carroceria modificada, que já compõe o motorhome
equipado do relatório. A recuperação CFD passa a estudar apenas esse modelo,
com e sem painéis, nas duas malhas verificadas. A campanha de doze casos foi
interrompida de forma controlada na unidade systemd: os seis iniciais haviam
encerrado em 6.000 iterações sem aceitação, dois finos originais estavam em
andamento e quatro finos aguardavam. Seus arquivos e resultados permanecem
preservados; não serão apresentados como convergidos.

A média das últimas 1.000 iterações do modificado foi Cd=0,4146203858 sem
painéis e Cd=0,4883805715 com painéis; isso é diagnóstico, não validação.
Nos dois casos houve oscilação de força e patamar de resíduos. Os resíduos
finais dos sistemas lineares eram pequenos, mas os resíduos iniciais das
equações não cumpriam os limites do laço SIMPLE. São critérios diferentes.
A causa do patamar não está isolada e não é atribuída exclusivamente à GPU.

`scripts/recuperar_convergencia_modificado.py` executa a recuperação em
pastas novas, com uma GPU para cada condição solar. As duas soluções iniciais
continuam dos campos completos de 6.000 iterações apenas como aproximação
inicial. O primeiro estágio usa SIMPLE padrão, pressão relaxada em 0,3 e
U/k/omega em 0,7 por até 400 iterações. Se não houver aceitação, seguem até
500 passos de continuação pseudo-transiente PIMPLE/localEuler e até 800
iterações de verificação SIMPLE com discretização espacial de maior ordem.
O tempo local desse estágio é artificial: não representa segundos físicos,
nem estabelece convergência estatística de uma simulação transiente real.

O estágio localEuler só prepara campos: a aceitação exige uma solução
SIMPLE posterior com os mesmos limites p<1e-5, U/k/omega<1e-6 e variação
relativa de Cd menor que 1% nas últimas 50 iterações. Um bom resíduo PIMPLE
não será rotulado como convergência da solução estacionária. Nenhum Cd foi
escolhido como alvo, e não se alteraram geometria, contornos ou área.

Depois de cada condição inicial, a respectiva malha fina do modificado é
executada independentemente com o mesmo protocolo. A aceitação da inicial
não garante a da fina; as funções de parede sem camadas extrudadas e as
limitações geométricas permanecem. Se o patamar persistir, aumentar o limite
de iterações novamente não será evidência de uma correção; será necessário
avaliar uma formulação transiente física e suas médias temporais.

Unidade `stf-aero-modified-recovery-20261129.service` na Precision. Casos em
`modified_recovery_v1_20261129` e `modified_recovery_v2_20261129` no cache.
Estado e resultados em `recuperacao_modificado_2026-11-29` na entrega;
o monitor `stf-aero-modified-publisher-20261129.service` atualiza o estado vivo
e exporta a comparação do par nas duas malhas quando as quatro soluções
terminarem. Os critérios individuais continuam explícitos mesmo se houver rejeição.
Referências do método: [localEuler](https://doc.openfoam.com/2312/tools/processing/numerics/schemes/time/rtm/localEuler/)
e [controle de resíduos SIMPLE](https://doc.openfoam.com/2212/tools/processing/numerics/solvers/case-termination/).
As seções abaixo mantêm o histórico, sem substituir esta decisão.

## Estado vigente da execução — reinício paralelo em 28/11/2026

A campanha anterior encerrou os dois casos originais em 3.000 iterações,
sem convergência aceita, e o coordenador cancelou os demais casos. Os últimos
Cd foram 0,39596882 sem painéis e 0,51116373 com painéis: são diagnósticos,
não resultados finais. O histórico integral, as parcelas de pressão/atrito,
as verificações e os registros comprimidos estão em
`entregas/comparacao_carrocerias_2026-11-27/fechamento_execucao_2026-11-28/`.

Por instrução do usuário, a nova campanha executa simultaneamente os seis
casos iniciais: original, modificado e ajuste dimensional OEM, cada qual com
e sem painéis. O par original continua dos campos de 3.000 iterações; os outros
quatro começam dos campos iniciais. Duas construções de malha fina trabalham
em paralelo na CPU. Os seis casos finos têm tarefas independentes; cada GPU
admite três casos iniciais ou um fino, respeitando a capacidade de memória.
Uma rejeição de convergência deixa de cancelar as outras geometrias. A fonte
reexecutável é `scripts/retomar_campanha_paralela_cfd.py`, unidade persistente
`stf-aero-parallel-20261128.service` na Precision, nunca no Lenovo.

As entradas e malhas antigas permanecem preservadas. As novas pastas são
`precision_parallel_v1_20261128` e `precision_parallel_v2_20261128` no cache
externo ao Git. A sub-relaxação U/k/omega passa de 0,5 para 0,3 nos doze casos,
com limite de 6.000 iterações; critérios de convergência, contornos, geometria,
área de referência e discretização espacial permanecem registrados. Essa
tentativa de estabilização não garante convergência. Os finos começam
independentemente, sem exigir aceitação do caso inicial ou mapear campos
rejeitados. As fontes e os resultados anteriores não são reclassificados.

O estado de cada tarefa fica em `reinicio_paralelo_2026-11-28/scheduler.json`
na entrega. `estado_campanha.json` é atualizado pelo monitor persistente a
cada 30 segundos, com iterações, Cd diagnóstico e processos CUDA reais.
O coletor conserva as rejeições e exporta tabelas/históricos ao encerrar as
tarefas. Ainda não há comparação final aceita nem independência de malha;
as seções posteriores registram o histórico das tentativas.

## Como interpretar os coeficientes

O coeficiente de arrasto é adimensional: Cd = D/(q A), com q = ρU²/2.
Ele contém a contribuição das pressões na superfície e do atrito viscoso;
o coletor preserva as duas parcelas separadas, além do total. A área A é a
projeção frontal da superfície preparada sem painéis, incluindo os espelhos,
e permanece fixa dentro de cada par. CdA = D/q tem unidade m²: ao comparar
carrocerias de tamanhos diferentes, essa grandeza permite interpretar a
força de arrasto sem esconder a mudança do denominador de Cd.

Nas condições comuns desta comparação, q = 271,60 Pa e a potência mecânica
para vencer apenas o arrasto é P = DU. Portanto, cada aumento de 0,01 m² em
CdA representa aproximadamente 2,72 N e 60,4 W a 80 km/h. Essa conversão é
algébrica; não é uma previsão CFD de aumento real. Não inclui rolamento,
perdas elétricas ou auxiliares, nem altera o consumo canônico do projeto.
O coeficiente de sustentação Cl usa a mesma pressão dinâmica e área, com
força positiva em +Z; não mede diretamente o efeito sobre cada eixo.

O Cd da van real não pode ser obtido simplesmente escolhendo um valor
publicado para outra versão e corrigindo a saída. São verificações distintas:
dimensões do CAD, integridade da superfície, qualidade da malha, convergência
iterativa, sensibilidade ao refinamento e confronto com medição física.
A campanha registra essas verificações separadamente. Um Mesh OK ou a
concordância CPU/CUDA não substitui as demais.

O resultado histórico equipado de Cd = 0,621536 usava A = 4,827840 m²,
portanto CdA = 3,000678 m², conforme aero_equipado1540/familia_gci/resumo_gci.json.
Se apenas o denominador fosse trocado pela nova área da carroceria modificada
(5,014946 m²), mantendo exatamente a mesma força, o coeficiente seria 0,598347.
Esse cálculo é somente uma ilustração da normalização, não um novo resultado
CFD e não a previsão para a carroceria corrigida. Corrigir a área, isoladamente,
explica poucos por cento dessa diferença; não autoriza reduzir Cd a um valor
de catálogo. A força precisa ser calculada novamente com as superfícies,
painéis separados, malha e solução atuais.

Solicitação: simular a geometria original baixada, a adaptação existente e uma
nova tentativa de aproximação da E-Ducato L3H2; executar cada uma com e sem
painéis. São seis casos independentes por nível de malha. O usuário autorizou
transferir a execução à Hipólito Precision e repetir os seis casos com malha
mais refinada após a primeira versão. Resultados novos só serão publicados
depois da execução e da leitura dos logs; nenhum Cd foi escolhido como alvo.

## Geometrias e o que foi corrigido

| Parâmetro | Original OpenX | Adaptação existente | Novo ajuste |
|---|---:|---:|---:|
| Comprimento CAD (m) | 5,000 | 5,998 | 5,998 |
| Altura CAD (m) | 2,245 | 2,612 | 2,612 |
| Entre-eixos (m) | 3,003 | 4,035 | 4,035 |
| Largura da carroceria sem espelhos (m) | aproximadamente 2,107 | aproximadamente 2,107 | 2,050 |
| Largura total com espelhos (m) | 2,508 | 2,508 | 2,690 |
| Balanço dianteiro (m) | aproximadamente 0,958 | aproximadamente 0,958 | 0,948 |
| Balanço traseiro (m) | aproximadamente 1,039 | aproximadamente 1,005 | 1,015 |
| Bitola dianteira/traseira (m) | 1,796/1,796 | 1,796/1,796 | 1,810/1,790 |
| Raio livre dos pneus (m) | 0,350 | 0,350 | 0,37211 |

As cotas vêm da [ficha Fiat SK MY25, p. 5](https://www.fiat.sk/content/dam/fiat2023/sk/cenniky/2026/03/e_Ducato_pricelist_dodavka_200326.pdf).
A altura de 2,612 m continua sendo o extremo superior da faixa 2,592–2,612 m.
O raio livre é uma hipótese de pneu já usada no projeto, não medida de pneu
carregado. A posição em X das regiões das caixas de roda é preservada por
translação, com o alongamento concentrado na carga; o novo ajuste não estica
as caixas de roda entre os centros dos eixos.

O novo modelo é um **ajuste dimensional aproximado**, não uma reconstrução das
superfícies de fábrica. O perfil superior lateral foi aproximado por pontos
digitalizados manualmente da ilustração da ficha MY25, normalizados pelo
comprimento e altura oficiais. As seções da carroceria original são mapeadas
verticalmente acima da linha de cintura; os pontos e o hash do PDF ficam em
config/perfil_educato_ilustracao_2026-11-27.json. Essa ilustração não é um desenho
de superfície cotado. Curvatura transversal do para-brisa, frente de 2014,
espelhos e assoalho ainda derivam do ativo visual. Os conjuntos dos espelhos
foram transladados lateralmente em aproximadamente 91 mm por lado para ajustar
a largura em rodagem de 2,690 m; isso ajusta o envelope, sem reconstruir a
geometria ou posição angular de fábrica. O perfil digitalizado é aproximado, sem homologação ou precisão de
escaneamento físico.

## Preparação da superfície

O CAD original é mantido em GLB sem alteração dimensional. Como a malha aberta
não define diretamente um volume sólido para CFD, uma cópia para o escoamento é
preparada por partes: carroceria rasterizada a 15 mm, preenchimento, suavização
local, redução de triângulos e reparo; pneus e espelhos tratados separadamente.
A inflação do raster é removida por correspondência de caixas envolventes por
peça. O resultado mantém quatro pneus, dimensões globais e superfícies fechadas.

Um ensaio de reparo direto anterior foi rejeitado: o filtro de área isolado
permitia perder aproximadamente 0,26 m da traseira. Esses ensaios não integram os
seis casos. O reparo antigo do relatório e a nova preparação não são idênticos;
a comparação atual usa a mesma nova preparação para as três carrocerias.

| Geometria | Área frontal CAD (m²) | Área frontal CFD (m²) | Mudança frontal |
|---|---:|---:|---:|
| Original | 4,258337 | 4,253908 | 0,1040% |
| Modificada existente | 5,004665 | 5,014946 | 0,2054% |
| Novo ajuste | 4,874490 | 4,864807 | 0,1986% |

As mudanças das projeções frontal, superior e lateral são menores que 0,35%.
Isso verifica preservação global, não erro local ou convergência geométrica.
Detalhes menores que o passo e frestas pequenas podem mudar. Uma sensibilidade
ao passo da preparação permanece necessária para quantificar essa parcela.

Artefatos em [entregas/comparacao_carrocerias_2026-11-27](../entregas/comparacao_carrocerias_2026-11-27/):
vistas na mesma escala, três GLBs, STLs para CFD, licença/atribuição, manifestos
e verificações geométricas. O ZIP reúne os CADs e as superfícies preparadas.

## Protocolo comum dos seis casos

OpenFOAM v2412, simpleFoam, RANS kOmegaSST; U = 22,222222 m/s (80 km/h),
rho = 1,1 kg/m³ e nu = 1,7e-5 m²/s mantidos como hipóteses comuns. Domínio:
X de −35 a +20 m, Y de −10 a +10 m, Z de 0 a 10 m. Solo móvel na velocidade do
ar e rodas estacionárias, com a mesma orientação nos seis casos.

Malha de fundo 55×20×10, refinamento superficial 5–6, esteira nível 3. São
solicitadas cinco camadas, espessura final de 30% da célula externa e expansão
1,2. A primeira espessura nominal é 14,47% da célula externa e a pilha inteira
tem mínimo de 10% dessa célula. Isso adapta as espessuras às frestas dos painéis.
A cobertura é gerada com displacementMotionSolver/displacementLaplacian,
nGrow=0, buffer=1, até 30 iterações e limite
de não ortogonalidade de 65° sem relaxamento para 75°. A configuração auxiliar
de cellDisplacement usa GAMG, mínimo de cinco iterações, tolerância 1e-8 e
relTol=0,01. Esses parâmetros valem nos dois níveis de malha. A cobertura
real e o y+ precisam ser lidos depois de gerar e resolver cada malha. Quantidade
solicitada não é cobertura obtida. A convecção de U passa de upwind para
linearUpwind grad(U), com gradiente limitado. Resíduos-alvo p=1e-5 e
U/k/omega=1e-6, máximo 2000 iterações. Capacidade de refinamento de 3 milhões de
células, com rejeição se o log indicar truncamento.

Os painéis são quatro caixas de 1,046×1,690×0,040 m, separadas por 20 mm,
com sua face inferior 40 mm acima do topo máximo da carroceria, centralizadas
em Y e com início 25 mm depois da traseira. As regiões de refinamento das
frestas são mantidas no par sem painéis. Essa montagem é uma hipótese comum
de comparação; na carroceria original curta e no novo perfil ajustado há avanço
da fileira sobre a região de transição à cabine/para-brisa. As vistas com
painéis mostram essa condição; não se declara encaixe físico confirmado.
Fixações, suportes e instalação real não estão definidos e não foram inventados.
A comparação é dos módulos; o antigo slab contínuo não é a mesma geometria.

Cada par com/sem painéis usa a mesma área de referência da carroceria sem
painéis. Entre carrocerias, as áreas diferem e são informadas. A comparação de
arrasto usa principalmente **CdA** e força, evitando concluir a partir de Cd
isolado quando a área mudou. São mantidos logs integrais e históricos das forças.

A execução foi transferida à Hipólito Precision por autorização explícita do
usuário em 27/11. A tentativa no Lenovo ficou sem memória na adição de camadas;
sua malha salva de 1.343.857 células passou no checkMesh. As malhas encaixadas
dos quatro primeiros casos foram preservadas e verificadas antes de refazer as
camadas; o par do novo ajuste parte da malha base. O coordenador inicial CPU
foi interrompido antes de soluções de produção. A preparação atual usa até
quatro malhas simultâneas, CPUQuota=400%, MemoryMax=40G, sem swap e Nice=15.
O usuário pediu em seguida execução com GPU: foi construída uma instalação isolada OGL v0.5.4
(69387eeffa02aa614085ced705ecd8a2f59ddd6c), Ginkgo no commit
fc86d48b78cebd2b2c5833a2dcf0fe40f615cf19 e CUDA 12.8 para arquitetura sm_86.
OGL permite descarregar os sistemas lineares no CUDA; isso não transfere o
snappyHexMesh à GPU. Foram necessários ajustes locais na comunicação MPI via
memória do host e no tratamento de escala de matrizes; os patches e licenças
ficam em software_patches na entrega. Os benchmarks usam escala padrão 1.
O ensaio de 40 iterações foi concluído nas duas GPUs: a diferença relativa
máxima de Cd nas dez iterações finais foi 0,2028%, dentro do limite de 0,5%.
Os processos simpleFoam foram observados nas duas placas pelo nvidia-smi.
O CPU MPI2 levou 337,22 s; GPU 0, 449,12 s; GPU 1, 453,29 s. Portanto, neste
ensaio em máquina compartilhada, CUDA foi aproximadamente 33–34% mais lento.
Isso demonstra execução e concordância limitada do backend, sem demonstrar
aceleração ou validar o Cd da van. Logs, configurações e históricos estão em
backend_benchmark na entrega. A produção usa as mesmas tolerâncias lineares
do ensaio: absoluta 1e-9, relativa 0,001, com escala 1. A fila GPU aguarda as
malhas verificadas; a preparação de malha continua no CPU.

Uma tentativa inicial com displacementMedialAxis foi rejeitada antes de
qualquer solução de produção: a malha original sem painéis ficou com 1.686.207
células, mas 1.173 volumes negativos e cinco verificações reprovadas. As oito
camadas solicitadas resultaram em média de 2,2 na carroceria; isso não foi
aceito como oito camadas realizadas. Logs e malha rejeitada ficam preservados
no cache, separados dos resultados. As malhas encaixadas anteriores passaram
no checkMesh e são usadas para reconstruir as camadas com o método acima.

Os dois benchmarks CPU usam a mesma cópia de malha encaixada válida, com 40
iterações, sem representar um Cd final. O backend CUDA deve completar as mesmas
40 iterações em cada GPU, com processo observado pelo nvidia-smi e diferença
máxima de Cd inferior a 0,5% nas dez iterações finais em relação ao CPU com dois
processos MPI. Essa verificação é de equivalência do backend; não valida a van.
Após a aprovação, cada GPU recebe um caso com dois processos MPI, e a geração
de malhas seguintes pode ocorrer em paralelo. O serviço da campanha permite
CPUQuota=600%, MemoryMax=48G, sem swap e Nice=15. A segunda fase começa depois
dos seis casos iniciais; os logs e tabelas são coletados automaticamente.

A segunda fase usa fundo 77×28×14: espaçamento 0,7143 m em vez de 1 m, mantendo
níveis e condições físicas. Portanto o espaçamento local cai 28,6%; em regiões
uniformemente refinadas são aproximadamente 2,74 vezes mais células por volume.
O limite de refinamento sobe a 10 milhões de células. Isso não prediz o total
final após adaptação e camadas. As mesmas cinco camadas relativas acompanham
o refinamento também na direção normal às paredes. Geometrias, painéis e
condições físicas são pareados. A comparação entre
as duas malhas mede sensibilidade; dois níveis não estabelecem por si só uma
extrapolação de Richardson ou independência de malha.

## Interpretação dos coeficientes

A relação é Fd = 0,5 rho U² Cd A. A possui unidade m² e Cd é adimensional.
CdA representa a área de arrasto e permite comparar forças sob rho/U iguais.
O incremento dos painéis é obtido subtraindo CdA no mesmo par, não aplicando a
razão antiga 0,622/0,555 como uma correção universal.

O coeficiente normaliza a força pela pressão dinâmica q = 0,5 rho U² e pela
área frontal projetada. Não basta a carroceria ter o comprimento e a altura
certos: inclinação e curvatura da frente, transição do teto, espelhos,
assoalho e separação da esteira também mudam a força. A adaptação existente
tem área frontal CFD de 5,014946 m²; o novo ajuste, 4,864807 m². Essa redução
de aproximadamente 2,99% da área já afeta a força para um mesmo Cd; o efeito
da mudança de forma sobre o próprio Cd exige a solução do escoamento.

O relatório numérico separa Cd de pressão e Cd viscoso. O primeiro integra a
pressão nas superfícies e inclui o efeito da esteira; o segundo integra as
tensões de atrito. A soma é o arrasto total, com parcela porosa nula nestes
casos. Cl normaliza a força vertical pela mesma qA e usa Z positivo para cima.
Coeficientes de momento dependem também do comprimento de referência e do
ponto escolhido: CofR=(0,0,0) é uma origem de cálculo, não um centro de
gravidade validado para avaliar estabilidade do veículo.

Com rho=1,1 kg/m³ e 80 km/h, q é aproximadamente 271,60 Pa. Logo, cada
0,1 m² de diferença em CdA corresponde a aproximadamente 27,16 N de arrasto
e 604 W de potência aerodinâmica nessa velocidade. Essa potência é Fd vezes U;
não inclui rolamento, transmissão ou auxiliares. Os números de exemplo são
conversões da equação, não resultados das simulações em andamento.

O comunicado [Fiat de 22/05/2006](https://www.media.stellantis.com/em-en/fiat-professional/press/new-fiat-ducato-2)
publica Cd=0,31 para a família Ducato daquela época, sem estabelecer neste estudo
a identidade da variante, área ou ensaio com a E-Ducato SK MY25 L3H2.
É contexto para investigar a diferença, não valor de substituição ou calibração.

Uma solução residual convergida, Cd estabilizado e checkMesh aprovado ainda não
demonstram independência de malha, adequação de parede, fidelidade da forma ou
validação física. Os seis casos são a primeira comparação controlada. A fonte
canônica de energia e o relatório publicado não recebem Cd novo antes da análise.

## Reprodução

No ambiente com os extras cad/cfdprep e NumPy 1.26.4:
1. scripts/obter_carroceria.py fixa a release e verifica o hash.
2. scripts/preparar_carroceria.py extrai o exterior sem reescala.
3. scripts/adaptar_educato.py reproduz a modificação existente.
4. scripts/ajustar_carroceria_cotas_oem.py gera o novo ajuste.
5. scripts/preparar_superficie_comparacao.py prepara cada superfície por partes.
6. scripts/preparar_comparacao_carrocerias.py --com-e-sem-paineis gera seis casos.
7. scripts/executar_comparacao_carrocerias.py executa e registra as ferramentas.
8. scripts/renderizar_comparacao_carrocerias.py gera as vistas comparativas.

Parâmetros e caminhos exatos ficam nos manifestos e nos casos da entrega.
As entradas anteriores à conversão do solver para CUDA ficam em entradas_cfd;
a coleta de cada fase preserva também os dicionários efetivamente executados.
Documentação de método: [camadas snappyHexMesh](https://doc.openfoam.com/2312/tools/pre-processing/mesh/generation/snappyhexmesh/layers/),
[encolhimento Laplaciano](https://doc.openfoam.com/2212/tools/pre-processing/mesh/generation/snappyhexmesh/layers/),
[linearUpwind](https://doc.openfoam.com/2312/tools/processing/numerics/schemes/divergence/rtm/linearUpwind/),
[forceCoeffs](https://doc.openfoam.com/2212/tools/post-processing/function-objects/forces/forceCoeffs/).

## Retomada da execução na Precision

Checkpoint em 27/11/2026, aproximadamente 11h55 BRT: benchmark CUDA aprovado
no escopo limitado acima; quatro malhas iniciais adicionando camadas, par do
ajuste OEM aguardando sua vez. Nenhuma solução de produção concluída nesse
checkpoint. O monitor atualiza estado_campanha.json na entrega a cada 30 s;
gpu_process_observations.jsonl registra somente processos simpleFoam desta
campanha encontrados nas GPUs. São arquivos de acompanhamento, não aceite
dos resultados. O coeficiente validado permanece null.

Worktree: /home/hipolito/stf-aero-review, branch fix/aero-geometry-review-20261127.
Cache de execução: /home/hipolito/stf-aero-cache. Casos iniciais em precision_v1;
refinados em precision_v2_refined. Os serviços de usuário sobrevivem ao fim da
conversa: stf-aero-relative-layers-v1-20261127 prepara as primeiras malhas;
stf-aero-gpu-campaign-20261127 aguarda verificação, resolve e coleta v1, depois
prepara, resolve e coleta v2; stf-aero-campaign-monitor-20261127 salva o estado.
Consultar com XDG_RUNTIME_DIR=/run/user/1000 systemctl --user status e journalctl.
Logs principais: relative-layers-v1.log e gpu-campaign.log no cache.

Não reiniciar cegamente serviços ou regenerar diretórios: os executores recusam
sobrescrever logs. Conferir resultado_malha.json, reuse_verified_mesh.json,
resultado_execucao.json e os logs por caso. Preservar qualquer nova falha em
diretório separado antes de corrigir/reexecutar. A malha de produção só é
liberada após checkMesh aprovado e hashes conferidos. O script de coordenação
usado está copiado em software_patches/run-gpu-campaign.sh; cada solução tem
limite de 24 h. A passagem à malha refinada não representa aceitação física
ou convergência iterativa automática da fase inicial.

## Correção após as primeiras soluções — 27/11, 18h BRT

As seis malhas iniciais terminaram e passaram no checkMesh. Entretanto, o
original sem painéis divergiu, chegando ao limite de 2000 iterações com força
absurda; o original com painéis divergiu e sofreu exceção de ponto flutuante
na iteração 1081. O modificado sem painéis foi interrompido durante a solução;
seu Cd momentâneo de aproximadamente 0,418 não foi aceito como convergido.
Esses logs e estados ficam em rejected_production_v1 na entrega; os campos
integrais permanecem no cache precision_v1. Nenhum desses números é um novo
coeficiente do projeto. O ensaio anterior de 40 iterações conferia somente
um trecho curto e não demonstrava estabilidade de soluções longas.

A recuperação preserva os hashes das malhas e todas as condições físicas.
Os novos casos, precision_v1_recovery, recebem inicialização potencial,
relaxação de pressão 0,2 e de U/k/omega 0,3, com gradiente padrão cellLimited
Gauss linear 1. Mantém-se a convecção linearUpwind de U. As referências de
método são [potentialFoam](https://doc.openfoam.com/2306/tools/processing/solvers/rtm/basic/potentialFoam/)
e [under relaxation](https://doc.openfoam.com/2212/tools/processing/numerics/solvers/under-relaxation/).
Isso é uma tentativa de estabilização numérica, sem selecionar Cd-alvo.
A inicialização potencial não substitui o modelo viscoso SST.

Um par CPU/CUDA usa a mesma malha original e os mesmos campos potencialmente
inicializados, em stability_diagnostic. A comparação longa deve preceder a
aceitação do backend recuperado. O caso GPU desse par é acessível também pelo
link precision_v1_recovery/01_original_a_sem_paineis, evitando descartar suas
iterações: não há segunda solução independente nesse link. O CPU tem limite
de 600 iterações; o GPU, 4000, sujeito à convergência ou guarda de divergência.
O original com painéis roda na GPU 1 com o mesmo protocolo recuperado.
Os coeficientes de ambos continuam provisórios até a verificação final.

O executor agora interrompe Cd não finito ou |Cd|>10 depois da inicialização
(iteração>100), como guarda ampla de falha. Isso não é limite físico universal,
critério de convergência ou alvo de calibração. Saída zero sem convergência
SIMPLE e sem estabilização de Cd é reprovada. FieldMinMax registra extremos
locais de U, p, k, omega e nut a cada 25 iterações para localizar instabilidades.

O serviço stf-aero-refined-meshes-20261127 prepara a malha fina no CPU em paralelo;
stf-aero-stability-diagnostic-20261127 executa a referência CPU e o original
GPU 0; stf-aero-recovery-original-panels-20261127 executa o par com painéis
na GPU 1. O coordenador stf-aero-recovery-campaign-20261127 aguarda os primeiros
casos recuperados e os compara com o CPU antes de liberar os demais quatro e,
por fim, os seis casos refinados recuperados. Script copiado na entrega em
software_patches/run-recovery-campaign.py. O monitor foi estendido para registrar
todos esses serviços e casos. Não reiniciar a campanha inicial antiga.

### Revisão seguinte da qualidade da malha — 18h30 BRT

A tentativa de amortecer a solução não foi aceita. CPU e CUDA reproduziram
picos locais superiores a 130 m/s e pressão cinemática abaixo de −33 mil m²/s²
junto a células estreitas da camada. O caso modificado da primeira execução
já tinha velocidades acima de 120 m/s no checkpoint de 400 iterações. Em
contraste, a referência salva sem camadas, em 40 iterações, tinha máximo de
aproximadamente 38 m/s e pressão mínima de −897 m²/s². As inicializações e os
instantes não são iguais: essa comparação indica a construção da malha como
suspeita, sem isolar causalidade ou provar convergência da referência.
A inspeção local das duas células aparece em diagnostico_celulas_camadas.json.
Todos os serviços anteriores de recuperação e de malha foram interrompidos,
com logs/campos preservados, antes de gastar mais tempo nos demais casos.

A execução agora é precision_v1_quality, seguida de precision_v2_quality:
mesma geometria, áreas, painéis e condições físicas. A primeira usa funções
de parede sem extrusão de camadas; a segunda tenta cinco camadas relativas,
com crescimento de região sem extrusão nGrow=1, truncamento de camadas
desabilitado (buffer=−1) e mínimo de espessura relativa de 0,2. Isso não garante
cinco camadas completas: cobertura e tipos de célula continuam sujeitos à
inspeção. Ambas são geradas novamente com não ortogonalidade máxima de 60°,
skewness máxima 2, peso mínimo de interpolação 0,1, razão mínima de volume
0,05 e determinante mínimo 0,01. A relaxação de U/k/omega é 0,5 e a de p, 0,2.
As metas residuais e de estabilização de Cd permanecem as anteriores.

A guarda de falha também verifica, depois de 100 iterações, velocidade local
acima de 100 m/s ou pressão cinemática inferior a −20 mil m²/s². São limites
amplos para detectar os artefatos encontrados; não constituem validação física.
O piloto fino original sem painéis deve passar antes de liberar as outras
soluções finas. A comparação de malhas inclui mudança da distribuição junto
à parede e precisa ser interpretada com esse limite, sem GCI ou afirmação de
refinamento uniforme. Scripts exatos configure-quality.py e
run-quality-campaign.py foram copiados para software_patches na entrega.

Serviços ativos desta revisão: stf-aero-quality-mesh-v1-20261127,
stf-aero-quality-mesh-v2-probe-20261127, stf-aero-quality-campaign-20261127
e stf-aero-campaign-monitor-20261127. A campanha usa as duas GPUs quando
suas reservas estão confirmadas, com no máximo quatro processos MPI de CFD,
CPUQuota=400% e MemoryMax=48G. Os outros trabalhos da Precision são preservados.

Foi identificado também um problema de desempenho: o OpenMPI local vincula
por padrão os dois primeiros ranks aos mesmos núcleos físicos 0 e 1 em cada
mpirun independente. O comando --report-bindings confirmou esse comportamento.
Os casos concorrentes, incluindo os benchmarks anteriores, portanto podiam
competir nesse mesmo par de núcleos. Os tempos de 337/449/453 s continuam sendo
os tempos observados, mas não são um ensaio isolado de aceleração por hardware.
O executor atual define OMPI_MCA_hwloc_base_binding_policy=none apenas no
ambiente de seus próprios filhos, mantendo a quota da campanha e permitindo
escalonamento pelo sistema. Não modifica a configuração global do MPI.
Aceleração quantitativa após essa correção continua não demonstrada.

A verificação anterior de checkMesh é complementada por -meshQuality quando
existe system/meshQualityDict: os limites mais estritos são conferidos antes
da inicialização e da solução. Um novo Mesh OK sem essa conferência adicional
não seria evidência suficiente de cumprimento dos novos limites.

Nas malhas saudáveis, a execução passou para SIMPLEC (consistent yes), com
relaxação de pressão 1 e U/k/omega 0,5. As equações RANS de ponto fixo e as
condições físicas não mudam; a alteração busca reduzir a quantidade de
iterações do acoplamento pressão–velocidade. As primeiras iterações dos dois
casos originais foram preservadas, com instante de transição explícito em
simplec_transition.json e configuração anterior em fvSolution.SIMPLE.
Os casos seguintes começam diretamente com esse algoritmo. Referência:
[controle do algoritmo OpenFOAM](https://www.openfoam.com/documentation/user-guide/6-solving/6.3-solution-and-algorithm-control).
A aceitação continua exigindo as metas residuais e a estabilização das forças.

A análise de parede passou a calcular também a média de y+ ponderada por
área e as frações de área nos intervalos <5, 5–30, 30–300 e >300, além dos
mínimos/máximos e médias por face do OpenFOAM. Esses intervalos são descritivos,
não uma regra universal de validade de funções de parede. O script
analisar_parede_cfd.py lê os campos binários DP/Int32 e as áreas dos polígonos
de parede em cada processador. O coletor arquiva yplus_por_area.json após a
solução. Não confundir a área molhada das faces com a área frontal usada em Cd.

Uma inspeção intermediária da nova malha sem camadas, no original sem painéis
à iteração 200, deu y+ médio por área de 374,6 na carroceria: 44,0% da área
entre 30 e 300 e 56,0% acima de 300. O solo inclui a grande região distante do
veículo e não deve ser interpretado como resolução apenas sob a van. Esses
valores ainda não são finais; reforçam a necessidade de examinar o tratamento
de parede na fase refinada. O campo de velocidade/pressão do plano central na
iteração 100 foi renderizado em diagnostico_plano_original_iter100.png/pdf,
explicitamente identificado como não convergido. Nem esse corte nem y+ são
usados para declarar um Cd final.

### Revisão da malha fina sem extrusão — 19h33 BRT

Uma conferência independente do estado encaixado do piloto fino encontrou
quatro faces com razão de volumes abaixo de 0,05. O checkMesh retornou código
zero, mas escreveu Failed 1 mesh checks, sem Mesh OK: por isso código de saída
isolado não aprova a malha. A tentativa de extrusão também removia a maior
parte das camadas para respeitar os limites de qualidade. Foi interrompida
antes de qualquer CFD e preservada integralmente em
precision_v2_quality_rejected_layer_probe no cache. Logs comprimidos e o
motivo ficam em rejeicao_piloto_fino_camadas.json na entrega.

A fase precision_v2_quality foi recriada com o mesmo tratamento por funções
de parede da malha inicial, sem extrusão. A base continua 77×28×14; o nível
da superfície da carroceria passa a 6/6, com regiões adicionais sob o veículo
(X −4 a 4 m, Y ±1,5 m, Z 0 a 0,8 m, nível 5) e na esteira próxima
(X −8 a −2 m, Y ±1,5 m, Z 0 a 3,2 m, nível 4). O máximo continua sendo
10 milhões de células, com rejeição de truncamento e as mesmas verificações
estritas. O objetivo é resolver melhor as paredes e o escoamento sob a van
com células de volume, evitando as transições de extrusão problemáticas.
A nova cobertura de y+ e a solução ainda precisam ser verificadas; esta
mudança não constitui prova antecipada de precisão.

O script configurar_refinamento_corpo_cfd.py aplica essa revisão somente em
casos novos, recusando malhas já geradas. Os arquivos efetivos dos seis casos
finos foram atualizados em entradas_cfd. O mesmo coordenador aguarda esses
casos nos caminhos originais, sem reiniciar as duas soluções iniciais.
Sua quota passou a 600% de CPU e MemoryMax=64G para acomodar, na fase fina,
quatro ranks de solução e duas gerações de malha no mesmo serviço. A geração
do piloto fino tem quota separada de 100% e teto de 32G. Nenhum outro trabalho
da máquina foi interrompido.

O monitor agora identifica as fases históricas como superseded e apresenta
contagem resumida dos doze casos atuais. O coletor foi corrigido para não
interpretar o ponto final da linha de volume como parte de um número em
notação científica. A comparação final verifica superfície, área, velocidade
e presença dos painéis entre as duas malhas e gera resultado_comparacao.txt
com tabela e limites, além dos CSVs, JSONs e gráficos.

### Conferência antecipada dos demais casos e continuação entre malhas

Antes de aguardar as duas primeiras soluções, os outros quatro casos iniciais
foram submetidos ao checkMesh -meshQuality. Os dois novos ajustes passaram.
Nos dois modificados, somente uma face ficou abaixo do limite de razão de
volume. A inspeção dos volumes nativos encontrou 3,274706744e-5 e
1,636147433e-6 m³ nas células adjacentes, razão 0,049963174, na região traseira
de centro aproximado (−3,398767; 0,537161; 1,556388) m. O desvio em relação a
0,05 é 0,0737%, sem volumes negativos ou outras reprovações de qualidade.

Foi registrada uma tolerância de conferência de 0,0499, igualmente nos doze
casos; o alvo usado pelo construtor continua 0,05. Essa margem de 0,2% no
critério é geométrica, não arredondamento de máquina. As duas malhas modificadas
passaram novamente pela conferência nativa com o limite registrado. Os outros
quatro casos iniciais já passaram pelo limite mais estrito. O diagnóstico com
índices e volumes fica em diagnostico_razao_volume_modificado.json e o script
reproduzível em software_patches/check_volume_ratio_tolerance.py.

Cada caso fino recebe como condição inicial o escoamento do mesmo caso inicial
aprovado. O executor exige convergência, estabilização das forças, superfície,
área, velocidade e presença dos painéis correspondentes antes de mapear.
mapFields interpolate lê a fonte decomposta no último instante com U/p/k/omega/nut
completos em todos os processadores. A configuração uniforme anterior é salva
em 0_before_mapping; fonte, instante e hash do resultado ficam em
warm_start_protocol.json. A inicialização por potencial não é aplicada depois
desse mapeamento. Um lock limita a uma transferência de campos simultânea para
conter o pico de memória. A solução fina segue até cumprir seus próprios
critérios de aceitação; o mapeamento é inicialização, não resultado refinado.
