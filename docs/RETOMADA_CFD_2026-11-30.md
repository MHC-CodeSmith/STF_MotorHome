# CFD — estado vigente e entrega à revisão, 30/11/2026

**Campanha encerrada, sem novos cálculos pendentes nesta lane. Usuário decidiu concluir o trabalho com estimativas preliminares do CAD modificado, com/sem painéis. A revisão crítica recebeu essa decisão. Aceitação de escopo pelo usuário NÃO equivale a convergência numérica ou validação física.** Não reiniciar simulações nem trocar critérios só porque notas anteriores ainda dizem “em andamento”.

## Resultado efetivamente concluído

| CAD modificado | Sem painéis | Com painéis |
|---|---:|---:|
| Cd médio, últimas 500 iterações high_order | 0,4056232132 | 0,47023473324 |
| Cd final instantâneo de iteração | 0,40276733 | 0,46911129 |
| Amplitude Cd50 / média | 0,64345% | 1,33103% |
| Residual inicial final p | 0,003406900 | 0,003523827 |
| Residual inicial final Uy | 0,004947531 | 0,005531969 |
| CdA (m²) | 2,034179 | 2,358202 |
| Arrasto a 80 km/h (N) | 552,493 | 640,499 |
| Potência aerodinâmica a 80 km/h (kW) | 12,2776 | 14,2333 |
| Tempo de execução das duas etapas (s) | 5435,919 | 6026,210 |
| Exit code / aceitação estrita | 0 / não | 0 / não |

Par executado simultaneamente em ~1 h 40 min, dentro do limite solicitado de oito horas. Penalização relativa de Cd com painéis: **15,92895%**. Valores são médias de iterações estacionárias, não médias de tempo físico. A faixa Cd50 não é intervalo de confiança.

Aref comum=5,014946338723832 m²; U=22,222222 m/s; rho=1,1 kg/m³; nu=1,7e-5 m²/s. Força=0,5 rho U² CdA; potência acima é apenas arrasto aerodinâmico, não potência total de tração. Resultados/limitações não foram integrados ao YAML/energia/relatório principal por esta lane.

Método: OpenFOAM v2412 patch260127, RANS kOmegaSST, solo móvel, rodas estacionárias, sem camadas extrudadas; malhas 1.475.108/1.602.799 células, sem independência de malha demonstrada. SIMPLEC CPU MPI2/caso, **sem relaxação de pressão**, U/k/omega 0,7. GAMG p tolerance1e-8/relTol0,01; smoothSolver transporte1e-8/0,01. Inicialização não validada 7700; 150 passos upwind (somente estabilização), depois 650 com esquema original linearUpwind. Critérios originais p<1e-5, U/k/omega<1e-6, amplitude Cd50<1%; não foram atendidos integralmente.

As médias anteriores 0,404092/0,467336 eram igualmente não convergidas. A proximidade dos resultados não comprova precisão física. Candidatos transientes Co10 foram rejeitados por instabilidade (Co~47–49/desvio de Cd); **Co5 não foi executado**. URANS estrito antigo parou em t~0,130606/0,118534 s, antes da média após0,54 s. Não existe média URANS final nesta campanha.

## Arquivos e reprodução

Repo `/home/hipolito/stf-aero-review`, branch `fix/aero-geometry-review-20261127`; implementação local `a08685f`. Saída relativa **OUT**: `entregas/comparacao_carrocerias_2026-11-27/prazo_8h_2026-11-29/`.

- Entrega: `OUT/fechamento_cfd_8h.pdf`, `FECHAMENTO.md`, `final_status.json`.
- Evidência: `steady_status.json`, `steady_live.json`, os dois `*_steady_history.csv`.
- Inventário com hashes dos artefatos/logs/dicionários e derivados SI: `manifesto_fechamento.json`. Hashes dos campos volumosos não foram calculados.
- Cache fora do Git: `/home/hipolito/stf-aero-cache/steady_simplec_deadline_20261129/02_modificado_*`; `log.{upwind_stabilisation,high_order}`, `stage_inputs/`, campos completos em `processor*/`. Não apagar/reescrever esses dados.
- Scripts: `scripts/{cfd_estacionario_prazo,acompanhar_cfd_prazo,fechar_cfd_prazo,mostrar_estado_cfd}.py`.
- Auditoria da aula/fontes/tentativas: `docs/AUDITORIA_CFD_AULA_E_PRAZO_8H.md`. Antecedentes de CAD/visualização/máquinas: `docs/RETOMADA_CFD_2026-11-29.md` (histórico, serviços ali descritos como ativos já terminaram).

As units `stf-aero-{modified-recovery,physical-time,steady-deadline,deadline-8h-v2}-20261129` foram conferidas **inativas** em 30/11. Publicador fechou resultados ao terminar; timer de segurança repetiu fechamento às07:38 BRT. Reservas GPU0/GPU1/CPU expiraram; consultar/renovar o quadro antes de novo uso. Não interpretar expiração de reserva como falha de solver.

Para conferir: `python3 scripts/mostrar_estado_cfd.py --entrega entregas/comparacao_carrocerias_2026-11-27`. Executar `fechar_cfd_prazo.py` novamente **para executores**; não usar como simples visualizador. Shell precisou `sandbox_permissions=require_escalated` por falha bwrap; não contornar rejeições automáticas. Nenhum teste de software novo foi executado.

## Decisão editorial e mensagens já enviadas

Destino confirmado: lane **Revisão Crítica do Relatório**, sessão `c7626df5c2694880a67c63591664278d`. Notas `e62e4b2ac892` (resultados/evidências) e `7197a26a3739` (decisão editorial, Cuca e comparação Fiat), ambas enfileiradas com `woken=true`. **Não há confirmação de leitura nem de edição do relatório**. Não alegar integração concluída sem verificar a resposta da lane.

Usuário pediu: encerrar usando os Cd≈0,406/0,470 como suficientes para o objetivo acadêmico; justificar no estilo do Cuca; comparar com números online; incluir o parágrafo de Cuca com atribuição. Encaminhado como adoção preliminar por decisão de escopo, preservando a falha de residual, sem atribuir precisão/validação que não foi demonstrada. Redação sugerida enviada:

> Para os fins deste estudo acadêmico, adotam-se como estimativas preliminares os coeficientes de arrasto Cd≈0,406 sem painéis e Cd≈0,470 com painéis, correspondentes às médias das últimas 500 iterações da configuração modificada. A diferença de aproximadamente 15,9% permite quantificar, dentro do modelo adotado, a penalização aerodinâmica associada aos painéis. Os resultados foram considerados suficientes para a comparação de projeto nesta etapa, dadas as limitações de prazo e de escopo de otimização da carroceria; essa adoção não constitui validação experimental nem atendimento integral dos critérios numéricos de convergência.

Complementar que Cd50 passou apenas sem painéis e resíduos excederam limites em ambos. Não descrever resultados como “convergidos o suficiente” sem essa distinção.

Fonte primária Fiat, reverificada online30/11: [New Fiat Ducato,22/05/2006](https://www.media.stellantis.com/em-en/fiat-professional/press/new-fiat-ducato-2), Cd=0,31. Nossos valores são numericamente ~31%/~52% maiores; **não chamar essa diferença de erro**, pois versão/altura, configuração, Aref e ensaio equivalentes não foram demonstrados. Sem fonte primária confirmada de0,33. Frente adaptada, painéis, folgas e condições de simulação são hipóteses de diferença, não causas isoladas provadas. Área frontal maior sozinha não determina Cd normalizado; usar CdA ao discutir força/energia.

Cuca, página impressa20, captura fornecida pelo usuário `.../uploads/Screenshot_20261130-135503.Drive.png`:

> Considerando a falta de conhecimentos acerca de designs automotivos aerodinâmicos, conteúdo que não está presente em nenhuma matéria do curso de Engenharia Mecatrônica, visto que esta é focada em robótica, e não em automobilismo, consideramos esse resultado suficientemente satisfatório para os fins deste trabalho.

Incluir atribuição ao relatório de referência; a alegação sobre currículo é do autor citado, não verificação nossa. Cuca relata Cd0,687/A≈1,27m² para **outro carro solar/Fluent**; não importar esses resultados para o motorhome. A screenshot permanece na pasta de uploads, não foi publicada/copiada integralmente ao repo. A apostila SEM0571 fornecida não prescreve parâmetros CFD (ver auditoria).

## O que permanece aberto

Somente confirmar/incorporar a revisão editorial na outra lane, com transparência das limitações e rastreabilidade de eventuais derivados. Usuário pediu manter todas as informações atualizadas; este documento é o ponto de entrada. Não lançar mais campanhas por causa de antigas pendências.

**Publicação autorizada explicitamente pelo usuário em30/11: “You can push it to GitHub.”** A restrição anterior de publicação está superada para estes commits CFD/handoff. Destino: branch existente `fix/aero-geometry-review-20261127`, origin `MHC-CodeSmith/STF_MotorHome`, PR rascunho#10; sem merge emmain. A autorização e o push são posteriores aos avisos históricos de bloqueio nas notas29/11. Somente commits salvos serão enviados; estados modificados/arquivos não rastreados restantes ficam locais. Não usar `git add .`; preservar mudanças de outras frentes.

## Encerramento desta conversa — publicação confirmada

Usuário encerrou esta conversa e pediu passagem atualizada. **Push autorizado e concluído:** branch remota `fix/aero-geometry-review-20261127` em `5f3b09c60c633108aa15b4bfd34467b4a72732ad`, confirmado por `git ls-remote origin refs/heads/fix/aero-geometry-review-20261127`, igual ao HEAD local na conferência. Inclui evidências/handoff `4fc2b0d` e implementação `a08685f`. PR existente: https://github.com/MHC-CodeSmith/STF_MotorHome/pull/10 . Nenhum merge emmain, nenhuma nova simulação nem alteração do relatório principal por esta lane.

Revisão Crítica recebeu aviso do push/autorização na nota `324afe52c305`; recebeu também a consolidação documental na nota `db679b98401b`, além das duas mensagens técnicas/editoriais anteriores. Router confirmou enfileiramento e notificação; **leitura/incorporação ainda não confirmadas**. Próxima ação é consultar a lane `c7626df5c2694880a67c63591664278d` sobre a revisão editorial solicitada pelo usuário, usando os Cd como estimativas preliminares suficientes para o escopo acadêmico e sem inventar convergência. Não repetir campanhas CFD nem reenviar mensagens já encaminhadas sem necessidade.

Permanecem locais, fora dos commits enviados: alterações nos antigos `estado_campanha.json`/`gpu_process_observations.jsonl` e saídas não rastreadas de fases anteriores em `fechamento_execucao_2026-11-28/`, `recuperacao_modificado_2026-11-29/`, `reinicio_paralelo_2026-11-28/`, `resultados_disponiveis/`, `transiente_fisico_2026-11-29/`. Evidências finais da execução de oito horas **já estão versionadas/publicadas**. Cache volumoso permanece no Precision, nos caminhos acima; não foi enviado ao GitHub. Não apagar nem incorporar indiscriminadamente essas sobras.

Esta adição de encerramento é posterior ao push confirmado5f3b09c; verificar HEAD/remote ao retomar para identificar seu commit documental. Sem testes de software novos nesta passagem.
