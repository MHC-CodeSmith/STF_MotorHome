# Auditoria da apostila e CFD com prazo de oito horas — 29/11/2026

## O que a aula estabelece

Fonte fornecida pelo usuário: `Apostila_SEM0571_Prof_Cristiano_2025.pdf`, versão 0.4, Cristiano Bigonha Tibiriçá, EESC/USP, 2025. SHA256 `9b42b782ac52ec9f844de0626751f4f8cfae52195f06d4dfa4796e1e06bc1edc`. Texto extraído localmente com `pdftotext -layout`; 76 páginas não vazias. Arquivo recebido em `/home/hipolito/.omnigent/codex-native/3e3461e1ec9c4e6cf3261fe76b1dc4f2/uploads/`.

As páginas PDF 5–7 orientam definir requisitos e limitar a otimização pelas variáveis relevantes, pelo custo e pelo tempo. A página 6 inclui explicitamente a duração do projeto; a 7 discute soluções funcionalmente ótimas sob restrições. A apostila aborda transferência de calor, trocadores, hidráulica e refrigeração; **não fornece configuração OpenFOAM, critérios de residual CFD, Courant ou validação de Cd automotivo**. Portanto os limiares da campanha são escolhas numéricas do projeto, não instruções demonstradas do professor. Não se pode atestar tudo o que foi dado oralmente em aula a partir deste PDF.

A campanha anterior não era compatível com o novo requisito de oito horas: a extrapolação observada era de cerca de 90–100 horas. Rodar por mais tempo não resolve automaticamente as lacunas de malha/camada limite, geometria e validação. Os resultados anteriores Cd=0,404092/0,467336 são preliminares não convergidos.

## Pesquisa técnica — fontes primárias, acesso 29/11

- [OpenFOAM: solution and algorithm control](https://www.openfoam.com/documentation/user-guide/6-solving/6.3-solution-and-algorithm-control): tolerância absoluta/relativa, relaxação e corretores. Exemplos não são parâmetros universais. A versão desta campanha é v2412, não trocar a implementação por outra distribuição sem rastreio.
- [OpenFOAM: case termination](https://doc.openfoam.com/2306/tools/processing/numerics/solvers/case-termination/): distingue terminação estacionária por residual e controle dos corretores externos PIMPLE. A convergência dos sistemas lineares não equivale à convergência física/estatística.
- [OpenFOAM: fvSolution](https://doc.openfoam.com/2306/fundamentals/case-structure/fvsolution/): organização de solvers e controles.
- [OpenFOAM: CourantNo source](https://api.openfoam.com/2506/applications_2solvers_2incompressible_2pimpleFoam_2overPimpleDyMFoam_2CourantNo_8H_source.html): Co máximo e médio são diagnósticos distintos; o passo depende do fluxo e dos volumes locais. Não confundir estabilidade implícita com precisão temporal.
- [OGL, repositório dos autores](https://github.com/hpsim/OGL): a biblioteca acelera sistemas lineares; sua utilização não garante aceleração de todo o algoritmo. Nenhuma modificação de caching foi aplicada por suposição.

Os endpoints OpenFOAM retornaram 403 em algumas aberturas; os resultados indexados e fontes de código foram consultados. Não se adotou conselho de fórum como parâmetro validado.

## Diagnóstico e ação concreta

O transiente anterior tinha 2 corretores externos × 2 corretores de pressão × (1 correção não ortogonal + 1): **8 sistemas de pressão por passo**. Pressão final com tolerância 1e-8; transporte 1e-9/relTol 0,001. Nos logs, Co médio ~0,006 e máximo ~2, passo ~0,0002 s. Esta distribuição sugere restrição localizada do passo; não prova que aumentar Co seja aceitável.

Comparação CPU/GPU anterior (20 passos estacionários, decomposição/carga diferentes) foi inconclusiva para precisão e não demonstrou aceleração GPU: 371 s CPU4 vs 622 s CUDA2. Uma comparação CPU transiente iniciada em `physical_cost_probe_20261129` foi interrompida intencionalmente ao priorizar a triagem de prazo; não apresentar como benchmark concluído.

Nova triagem em `scripts/cfd_prazo_oito_horas.py`, unit `stf-aero-deadline-8h-20261129.service`:

- Modificado sem/com painéis em paralelo; mesma geometria, malha inicial, BCs, kOmegaSST, backward físico e campos de 0,1 s. Sem reinicialização do CAD ou alteração de Cd alvo.
- CPU nativa MPI2 por caso, quota total 400%, 24G. Pressão GAMG, tolerance 1e-6/relTol 0,05/pFinal relTol 0; U/k/omega smoothSolver, symGaussSeidel, tolerance 1e-7/relTol 0,01.
- PIMPLE: 2 externos, 1 pressão, 0 corretores não ortogonais: **2 sistemas de pressão por passo**. Comparação necessária porque correção não ortogonal foi reduzida (malha inicial sem painéis: máximo 59,73°, média 9,35°; checkMesh OK não valida solução).
- Candidatos maxCo 10 e 5, maxDeltaT 0,002 s. Triagem de 0,1 até 0,12 s: checar Cd interpolado por tempo físico vs referência anterior e entre Co10/Co5; máximo erro relativo <0,5%, valores finitos, exit 0, marcador End, diagnóstico local de continuidade <1e-6. Limiar é triagem escolhida, não regra de aula nem validação universal.
- Só selecionar candidato se **ambos os casos** passarem e a projeção de custo deixar margem de 10% no prazo. Janela curta não comprova independência temporal. Geometria e tratamento de parede continuam limitantes.
- Selecionado um candidato, continuar dos campos completos de 0,12 s até 2,7 s, média após 0,54 s e quatro blocos de 0,54 s. Estabilidade dos blocos <1% é diagnóstico; nunca rotular como validação experimental.

Durante a triagem, `stf-aero-modified-recovery-20261129` foi **congelado pelo systemd**, preservando memória/estado. Referência física anterior segue até haver comparação; se aprovada, será parada com logs/checkpoints preservados. Se nenhum candidato passar, o executor descongela a malha fina e registra a falha de viabilidade; o limite externo abaixo ainda encerra tudo no prazo.

## Prazo e recuperação

Início da nova unit: 29/11 23:42:16 BRT. Deadline interno: Unix `1796035156.2103527` (30/11 ~07:39 BRT). O limite é de execução/entrega, **não promessa de convergência**.

Um encerrador independente, `stf-aero-close-8h-20261129.timer`, chama `scripts/fechar_cfd_prazo.py` antes de oito horas, para os três executores CFD desta frente e gera `FECHAMENTO.md`, `final_status.json` e PDF local com as limitações. Não para robótica/ZED nem apaga dados. O último checkpoint completo fica preservado; não prometer gravação dos campos do último passo em caso de corte do prazo. Serviços de coleta podem terminar por observar executor inativo.

Saídas: `entregas/comparacao_carrocerias_2026-11-27/prazo_8h_2026-11-29/`; cache `physical_deadline_8h_20261129/{probe_co10,probe_co5,production}`. Cada caso tem `protocol.json` e hashes dos dicionários. `status.json` atualiza a cada 20 s; CSVs usam tempo físico. Monitor de desktop `scripts/mostrar_estado_cfd.py` exibe a rota de oito horas e distingue referência antiga.

Não atualizar relatório principal, YAML canônico ou energia usando resultados não revisados. Não publicar no GitHub sem autorização pendente. No prazo, informar honestamente o melhor resultado disponível e o que não passou, em vez de trocar critérios para fabricar aprovação.

## Correção após a primeira triagem (~23:46–23:50 BRT)

O candidato com apenas dois sistemas de pressão por passo foi **rejeitado antes de produção**: sem painéis, Co máximo saltou para ~48,60 enquanto o alvo era 10 e Cd desviou da referência. Logs preservados em `CACHE/physical_deadline_8h_20261129`; estado parcial em `OUT/prazo_8h_2026-11-29/rejected_two_pressure_status.json`. Não tratar esse candidato como ganho demonstrado.

Revisão atual: `stf-aero-deadline-8h-v2-20261129`, cache `physical_deadline_8h_v2_20261129`. Mantém 1 correção não ortogonal; 2 externos × 1 pressão × 2 = **quatro sistemas de pressão** por passo. Mesmo prazo original, mesmas portas de aceitação. O texto da primeira preparação acima descreve v1; consultar os `protocol.json` para o caso efetivo.

Fallback automático preparado em `scripts/cfd_estacionario_prazo.py`, unit `stf-aero-steady-deadline-20261129` (inicialmente aguarda a triagem física). Se nenhum candidato couber no prazo com concordância numérica, estacionário SIMPLEC nativo MPI2/caso: **sem relaxação de pressão**, relaxação U/k/omega 0,7; GAMG p 1e-8/relTol 0,01, smoothSolver transporte 1e-8/0,01. Parte dos campos iniciais não aceitos 7700 em cache separado `steady_simplec_deadline_20261129`; 150 passos upwind para estabilizar e depois 650 com o esquema original linearUpwind. Etapa upwind é numérica e não resultado final. Aceitação final permanece p<1e-5, U/k/omega<1e-6, amplitude de Cd50/média<1%; não afrouxar para fabricar aprovação.

Ao iniciar fallback, a referência física é parada com dados preservados; a malha fina fica estacionada para evitar competição. Unit do fallback também tem prazo externo; `fechar_cfd_prazo.py` encerra esta unit e inclui seu estado/diagnóstico em Markdown/JSON/PDF. A existência de um fallback não garante convergência em oito horas. Estado em `steady_status.json`. Não lançar outra campanha completa se uma das alternativas passar as portas e já estiver em execução.

A checagem read-only seguinte foi bloqueada por falha do serviço de aprovação automática por limite de uso da conta, não por decisão de risco. Nesta retomada o terminal voltou a funcionar; a revisão v2 já estava ativa e o timer não foi perdido. Não houve reinício por causa da limitação da conta.

## Estado efetivo às ~23:52 BRT

Revisão Co10 v2 também rejeitada e parada intencionalmente: sem painéis Cd~0,380875 perto de t=0,1033 s vs referência~0,406, Co máximo registrado ~47. Não esperar uma campanha divergente consumir o prazo. Evidência `rejected_v2_evidence.json`. **Co5 não foi executado**: não alegar que foi testado/rejeitado por precisão; não havia aceleração demonstrada suficiente e foi priorizada a alternativa estacionária.

`stf-aero-steady-deadline-20261129` está executando o par SIMPLEC CPU em paralelo, sem reiniciar a contagem de oito horas. Primeiras iterações custaram ~6–7 s; extrapolação inicial para 800 passos ~1,5 h, sujeita a mudança e sem promessa de convergência. Cd da etapa upwind não será promovido como resultado final. Referência física antiga parada intencionalmente; malha fina continua congelada.

Monitor/publicador `stf-aero-budget-publisher-20261129`, script `scripts/acompanhar_cfd_prazo.py`: a cada 30 s salva `steady_live.json` e CSVs de iteração/Cd por etapa. Quando o executor estacionário termina, chama o fechamento local imediatamente, sem esperar o timer. O timer independente permanece como limite máximo (~07:38 BRT). `fechar_cfd_prazo.py` encerra apenas os executores CFD desta frente, consulta logs efetivos ao fechar e gera `FECHAMENTO.md`, `final_status.json`, `fechamento_cfd_8h.pdf`; registra aceitação estrita ou falha. Não existe resultado final convergido neste instantâneo.
