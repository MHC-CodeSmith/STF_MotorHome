> **Estado CFD vigente (30/11): [RETOMADA_CFD_2026-11-30.md](RETOMADA_CFD_2026-11-30.md)** — campanha concluída; Cd 0,4056/0,4702 preliminares não convergidos, aceitos pelo usuário para o escopo acadêmico; decisão enviada à revisão. Trechos abaixo sobre execução ativa são históricos.

# Retomada CFD — 29/11/2026, 23:27 BRT

**Atualização prioritária (~23:44): usuário impôs prazo máximo de oito horas. Ler `docs/AUDITORIA_CFD_AULA_E_PRAZO_8H.md`. Nova unit `stf-aero-deadline-8h-20261129` faz triagem CPU Co5/10 em paralelo, com porta de precisão/custo antes da continuação física. Malha fina está congelada; referência física antiga segue temporariamente. Timer independente `stf-aero-close-8h-20261129.timer` encerra os executores da frente e gera fechamento local até ~07:39 BRT de 30/11. Estado vivo em `OUT/prazo_8h_2026-11-29/status.json`. Não confundir com o plano anterior de vários dias.**

## Decisão e resultado disponível

Usuário escolheu manter **a carroceria modificada**, com/sem painéis; campanhas original/ajustada foram paradas, dados preservados. Quer convergência, comparação e explicação do Cd, sem ajustar artificialmente para 0,31–0,33. **Nenhum resultado foi aceito como convergido ou validado.** Relatório principal e cálculos de energia não foram alterados.

Recuperação estacionária da malha inicial terminou normalmente, mas falhou nos critérios. Médias das últimas 500 iterações (não médias de tempo físico):

| Modificado | Cd médio | Faixa observada | CdA (m²) | Arrasto a 80 km/h (N) | Potência aerodinâmica (kW) |
|---|---:|---:|---:|---:|---:|
| Sem painéis | 0,40409224 | 0,398498–0,411244 | 2,026501 | 550,408 | 12,2313 |
| Com painéis | 0,46733584 | 0,461010–0,478788 | 2,343664 | 636,551 | 14,1456 |

Aref comum 5,0149463387 m²; U=22,222222 m/s, rho=1,1 kg/m³, nu=1,7e-5 m²/s. OpenFOAM v2412 patch260127, kOmegaSST, solo móvel, rodas estacionárias, sem camadas extrudadas. Malha inicial: 1.475.108/1.602.799 células. Aceitação estacionária: p<1e-5, U/k/omega<1e-6 e amplitude Cd das últimas 50/média<1%. Sem painéis terminou com Uy≈0,004737 e amplitude 1,64%. `End`/exit 0 não significam convergência; faixa não é intervalo de confiança.

PDF preliminar de 3 páginas: `entregas/comparacao_carrocerias_2026-11-27/relatorio_modificado_2026-11-29/relatorio_cfd_modificado.pdf`; dados completos em `dados_relatorio.json`. Reproduzir com `scripts/gerar_relatorio_cfd_modificado.py`. Preferir esses dados completos ao snapshot parcial `preliminar_2026-11-29_1910`.

## Onde está tudo

- Host real: `hipolito-Precision-5860-Tower`, não foi verificada outra VM. Repo `/home/hipolito/stf-aero-review`, branch `fix/aero-geometry-review-20261127`, último commit antes desta nota `552a96b`.
- Cache fora do Git: `/home/hipolito/stf-aero-cache` (abaixo, CACHE). Entrega: `entregas/comparacao_carrocerias_2026-11-27` (OUT). Python: `CACHE/venv/bin/python`.
- Histórico técnico: `docs/COMPARACAO_CARROCERIAS_2026-11-27.md`. Campos/softwares grandes ficam no cache; não adicionar tudo ao Git. Arquivos de estado e históricos estão sendo escritos continuamente.
- Shell precisou `sandbox_permissions=require_escalated` por falha do bwrap. `rg` indisponível; usar buscas direcionadas. Não executar testes de software sem pedido, nem criar agentes sem autorização.

## Trabalhos ativos — último instantâneo às 23:26 BRT

Serviços systemd do usuário; usar `XDG_RUNTIME_DIR=/run/user/1000`.

| Serviço (sufixo `.service`) | Trabalho e último estado |
|---|---|
| `stf-aero-modified-recovery-20261129` | Malha fina, dois casos: sem painéis iteração 409 em `pseudo_transient_lts`, Cd 0,410796; com painéis iteração 377 em `standard_simple`, Cd 0,488739. |
| `stf-aero-modified-publisher-20261129` | Coleta resultados por fase e comparação de malhas ao terminar. |
| `stf-aero-physical-time-20261129` | URANS físico: sem painéis t=0,119306 s/582 passos/Cd 0,406283; painéis t=0,108083 s/560 passos/Cd 0,463094. Sem média física disponível. |
| `stf-aero-physical-monitor-20261129` | Atualiza `OUT/transiente_fisico_2026-11-29/physical_status.json` e CSVs a cada 30 s. |
| `stf-aero-paraview-view-20261129` | ParaView aberto no desktop real, snapshot de 0,1 s. |
| `stf-aero-desktop-status-20261129` | Terminal visível de acompanhamento, atualização a cada 5 s. |

Recuperação fina: `CACHE/modified_recovery_v2_20261129/02_modificado_*`; roteiro `scripts/recuperar_convergencia_modificado.py`, fases SIMPLE 400 → localEuler 500 → verificação estacionária 800. **localEuler é pseudotempo**, não tempo físico. Caso inicial concluído em `modified_recovery_v1_20261129` (campos finais 7700).

URANS: `CACHE/modified_physical_time_20261129/02_modificado_*`, roteiro `scripts/executar_transiente_modificado.py`. PIMPLE/backward, 2 corretores externos/2 pressão, maxCo=2, dt inicial=0,0001 s, máximo=0,002 s, alvo=2,7 s; descarte inicial até 0,54 s. Campos estacionários 7700 usados somente como inicialização. MPI 2 por caso; GPU0 sem painéis/GPU1 com painéis; pressão CPU GAMG, U/turbulência OGL CUDA. Quatro blocos de 0,54 s ainda pendentes; estabilidade de média não prova validação física.

**Pendência urgente:** serviço físico tem timeout de 172800 s (48 h), porém ritmo observado projeta vários dias para 2,7 s. Rever duração/estratégia com evidência; não prometer conclusão em horas. Fina usa CPUQuota 800%/64G; físico 400%/24G. Não parar tarefas externas de robótica/ZED.

Logs: `CACHE/{modified-recovery-20261129,physical-time-20261129}.log` e `log.pimpleFoam`/logs por fase nos casos. `scheduler.json` só muda nas transições; não usar sua idade para declarar travamento.

## CAD e a frente alta

Original é o asset visual OpenX `fiat_ducato_2014` (~5,000 m de comprimento, 2,245 m de altura, entre-eixos 3,003 m). Modificado é a adaptação existente de 5,998/2,612/4,035 m, corpo ~2,107 m e espelhos 2,508 m; móveis ficam separados na montagem. Ajustado é aproximação dimensional, **não CAD de fábrica**, com corpo 2,050 m/espelhos 2,690 m e perfil revisto; não foi adotado.

`scripts/adaptar_educato.py`: z `[0,1.35,2.245167732] → [0,1.35,2.612]`, alongamento de **40,979% acima de 1,35 m**, inclusive cabine. Perfil parece mais cheio que ilustração OEM alinhada por dimensões gerais; comparação manual não é medição da carroceria real. Área maior aumenta CdA, mas não determina sozinha Cd; não isolamos contribuição da frente. Original também deu ~0,397 sem painéis, não convergido: não atribuir toda diferença à testa.

Evidência reproduzível: `scripts/comparar_perfil_cabine.py`, `config/perfil_educato_ilustracao_2026-11-27.json`, `OUT/inspecao_visual_2026-11-29/perfil_cabine_modificado_vs_ilustracao.{png,pdf}` e `perfil_cabine_metodo.json`. Geometria não alterada nesta inspeção. CADs: `OUT/cad/{original,modificado,ajuste_oem}.glb`; montagem do relatório usa `entregas/parcial_2026-10-24/aurora_L3H2_proposta_m.glb` em `relatorio/montagem_cad.py:exterior()`.

Fonte primária Cd 0,31, sem equivalência de versão/ensaio demonstrada: https://www.media.stellantis.com/em-en/fiat-professional/press/new-fiat-ducato-2 (22/05/2006). Fonte da ilustração: https://www.fiat.sk/content/dam/fiat2023/sk/cenniky/2026/03/e_Ducato_pricelist_dodavka_200326.pdf , p.5. Não foi confirmada fonte primária de 0,33.

## Visualização e desempenho

ParaView 5.11.2 extraído localmente em `CACHE/software/paraview-local/root`, sem instalação sistêmica. Estado/imagem `OUT/inspecao_visual_2026-11-29/inspecao_cfd_modificado.{pvsm,png}`; script `scripts/abrir_inspecao_paraview.py`. Casos somente para visualização em `CACHE/visualizacao_cfd_20261129`: campos completos 0,1 s hardlinked; **não editar/chmod esses campos**. Snapshot não convergido, não média nem atualização ao vivo. Cp=p/(0,5 U²), p cinemático.

Desktop DISPLAY=:1 estava **bloqueado**; usuário precisa desbloquear a sessão remota. Não tentamos desbloquear nem acessar outra VM. XAUTHORITY=/run/user/1000/gdm/Xauthority. Dependências locais exigem LD_LIBRARY_PATH no `root/usr/lib/x86_64-linux-gnu` e PYTHONPATH no `root/usr/lib/python3/dist-packages`.

Benchmark inicial de 20 passos finos: CPU4 371 s vs CUDA MPI2 622 s (GPU 1,677× mais lenta nesse recorte); diferença Cd máxima 1,7683%, falhou triagem de 0,5%. Carga compartilhada/decomposição confundem comparação; não prova bug CUDA nem velocidade sustentada. `OUT/recuperacao_modificado_2026-11-29/desempenho_cpu4/{benchmark_protocol,comparacao_desempenho}.json`, `scripts/comparar_desempenho_cfd.py`. Não alterar solver/caching com base em suposição.

2×RTX A2000 12GB, Xeon w3-2435/16 threads, ~125 GiB RAM. Recursos `lab-gpu0`, `lab-gpu1` renovados ~23:14 BRT por 240 min (expiram ~03:14 BRT 30/11), sessão `cd3935d2b3d0495f8cfb801cdf9b6491`. Consultar ferramentas `omnigent sys_resource_status` antes de renovar; expiração da reserva não para processos. Disco ~83GB livres às 19:35; evitar cópias integrais desnecessárias.

## Retomar agora

```bash
cd /home/hipolito/stf-aero-review
export XDG_RUNTIME_DIR=/run/user/1000
python3 scripts/mostrar_estado_cfd.py --entrega entregas/comparacao_carrocerias_2026-11-27
systemctl --user status stf-aero-physical-time-20261129 stf-aero-modified-recovery-20261129 --no-pager
```

Prioridade: conferir avanço real/erros e timeout físico; finalizar coleta fina e avaliar critérios honestamente; só integrar resultados revisados ao relatório principal. Não reiniciar original/ajustado sem nova decisão. `scripts/acompanhar_transiente_modificado.py` acompanha estatísticas; `scripts/processo_cfd_monitorado.py` tem guarda física após 0,01 s.

**Publicação bloqueada:** repo público `MHC-CodeSmith/STF_MotorHome`, PR rascunho #10; último push `4fefb6b`. Aprovação automática rejeitou push dos novos arquivos por falta de autorização de publicação pública. Pergunta ao usuário pendente, sem resposta; não repetir push nem contornar. Commits locais são permitidos. Não usar `git add .`: há estados vivos e resultados não rastreados. Não confundir notas antigas de relatório publicado com esta campanha CFD ainda local.

## Verificação após compactação — 29/11, ~23:35 BRT

Ambos os serviços continuam ativos, sem erro fatal no monitor. Estado físico observado:
- `02_modificado_a_sem_paineis`: t=0.122805 s, 599 passos, Cd instantâneo=0.40725947; 3.97 h de solver. Extrapolação linear até 2,7 s: 87.2 h totais (estimativa, ritmo pode mudar).
- `02_modificado_b_com_paineis`: t=0.111219 s, 576 passos, Cd instantâneo=0.46243865; 3.97 h de solver. Extrapolação linear até 2,7 s: 96.3 h totais (estimativa, ritmo pode mudar).

Malha fina: sem painéis passo 412 (pseudotempo), Cd 0,410821; painéis passo 387 (SIMPLE), Cd 0,485987. Nenhum aceito.

**Timeout confirmado no código**, não no systemd: `processo_cfd_monitorado.run` recebe 172800 s em `scripts/executar_transiente_modificado.py:183`; `RuntimeMaxUSec=infinity`. Alterar somente a unidade ou o arquivo Python não muda o limite já carregado pelo processo. Não foi reiniciado/interrompido nenhum solver. Antes de 01/12 ~19:35 BRT, preparar continuidade a partir de checkpoint ou estratégia comprovadamente mais rápida; preservar a origem temporal e o histórico ao retomar.

**~23:50 BRT:** primeira triagem Co10 com dois sistemas de pressão rejeitada por Co~49/desvio de Cd. Revisão ativa `stf-aero-deadline-8h-v2-20261129` mantém quatro sistemas de pressão. `stf-aero-steady-deadline-20261129` aguarda automaticamente; se físico não passar custo/precisão, executa SIMPLEC sem relaxação de pressão e com estabilização upwind150 + high-order650 (mesmos critérios finais). `steady_status.json` separado. Encerrador inclui fallback. Não relançar v1 rejeitada.

**Estado efetivo ~23:52:** Co10 v2 também rejeitado (Cd~0,381 vs~0,406 na referência; Co~47); Co5 NÃO executado. Fallback SIMPLEC já roda em paralelo; unit `stf-aero-steady-deadline-20261129`, cache `steady_simplec_deadline_20261129`. Primeiras iterações ~6–7 s; estimativa inicial da sequência ~1,5 h, não promessa de convergência. Referência física antiga parada intencionalmente; fina congelada. `stf-aero-budget-publisher-20261129` atualiza `steady_live.json`/CSVs e gera fechamento local ao acabar o solver, antes do timer se possível. Consultar este estado antes de antigas tabelas. Todos os tempos finais continuam sujeitos ao prazo original; não há resultado aceito ainda.
