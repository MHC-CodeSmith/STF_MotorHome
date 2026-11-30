# Retomar a revisão independente — atualizado no fechamento em 27/11/2026

**Escopo:** usuário pediu avaliação rigorosa do Aurora Solar como professor, contra
relatório, enunciado, apostila, código e referências externas; depois pediu aprofundar
hipóteses/explicações e continuar buscando lacunas. **Quatro pareceres entregues (último: critérios e conclusões).**
Após salvar o contexto, pediu continuar; complemento de critérios concluído. Sem execução pendente. Correções permanecem
abertas; **modelo e configuração não foram alterados; a reescrita textual começou em29/11 (ver etapa1 abaixo). Sem commit/push.**

## Começar aqui

- Repo público: https://github.com/MHC-CodeSmith/STF_MotorHome .
  Clone esparso isolado: `/tmp/tibira_review/STF_MotorHome`.
  Snapshot: `371dfe22a54ca0fcb125492a68b55a4263ae77e3` (não presumir main atual).
- Artefatos duráveis: `/home/hipolito/artifacts/aurora_review_2026-11-26/`.
  PDFs: `Aurora_Solar_Professor_Style_Review.pdf` (10p),
  `Aurora_Solar_Hypotheses_and_Explanation_Review.pdf` (12p),
  `Aurora_Solar_Additional_Review_Findings.pdf` (7p),
  `Aurora_Solar_Acceptance_and_Conclusions_Review.pdf` (3p). Fontes, geradores e JSONs juntos.
- Pareceres editáveis no repo: [hipóteses](REVISAO_HIPOTESES_E_EXPLICACOES_2026-11-26.md),
  [novos achados](REVISAO_ADICIONAL_INTEGRACAO_2026-11-26.md),
  [critérios/conclusões](REVISAO_CRITERIOS_E_CONCLUSOES_2026-11-26.md).
  [Evidência detalhada e medições anteriores](REVISAO_EVIDENCIAS_NUMERICAS_2026-11-26.md).
- Anexos: `/home/hipolito/.omnigent/codex-native/41bdc74a1116443f59b42cf9b53bc08f/uploads/`:
  `relatorio (2).pdf`, `Apostila_SEM0571_Prof_Cristiano_2025.pdf`,
  `Projeto Sist. Térmicos e Fluídicos 2026 (1).pdf`. Textos extraídos: `/tmp/tibira_review/`.
  Páginas citadas são impressas; PDF = impressa + 1. Relatório: 41 páginas.
- Anexo e `relatorio/relatorio.pdf` idênticos: SHA256
  `960585d464a2366fe278b05e422c43b3544556286f7f25ba5be644985ece85c6`.
  Cenário `maxeon1560_independente`; config SHA256
  `047c725c8f26f5dbf4c824aaffeb92d09272f12a4e5e181e5e059c5eb3a4396b`.

## Correções prioritárias ainda não aplicadas

1. Interface FV→tração CCS2 não selecionada/demonstrada; piso0,38kW e η0,90 hipotéticos.
2. Mapa de perdas do motor não alimenta missão (que usa ηbateria–roda0,90).
   Mesma política18h/20,5kmh: baseline214,7556dias; usando mapa+ηinv0,98 assumido,
   replay281,7528dias. Sensibilidade de coerência, não previsão real/reotimização.
3. I35 compara65°C de entrada do inversor à entrada QUENTE do radiador. Saída fria
   nominal55,12°C vs quente66,84°C; definir ordem do circuito antes de concluir.
4. CAD sobe119,1kg de US5000 em0,320m; inventário mantémCG antigo0,941535m.
   Efeito isolado+9,427mm. Massa4042,7826kg e margem207,2174kg reproduzidas.
5. **LG CV9011*C4A exclui aplicações móveis:** manual oficial MFL71425659 Rev09,
   p12, visualmente confirmado. Extração web OMITE frase; NÃO alegar revisão liberou uso.
   Fonte: https://gscs-b2c.lge.com/open/downloadFile?fileId=oERSXn2h4HplpC687qHZKA .
   Prova local: `/tmp/tibira_review/lg_manual_rev09_p12.png`; Rev01 também exclui.
6. Solar tabela2 muda orientação:08–16 usa75°O; demais45°N. Com45°N, portáteis
   0,26946 vs0,37133kWh; total6,20937 vs6,31124. Parecer2 foi qualificado.
7. Os539km até reserva incluem solar: bateria88,2kWh sozinha≈446,38km;
   total539km demanda106,50kWh (~18,3solar). Corrigir atribuição, não distância.
8. Cargas extras **hipotéticas** contínuas no banco serviços0/25/50/100W, mesma política
   a5min:214,7847/236,7813/263,8021/343,7604dias.18W inversor já incluídos no baseline.
9. Armário444W/145m³h precisa caminho de calor/ar coerente comHVAC100Wequip/62m³h.
   Água: inventário85Ltanque+15Lboiler vsoperação100Llimpa; lavagem60+68,8=128,8L.
   Reserva100mminversor existe:2mm são AO envelope, não À carcaça. Viga invade15mm
   da reserva; verificação antiga só inclui equipamentos. LayoutB porta fica6mm curta.
10. CFD semdeckCd0,5555 alto vsFiat histórico0,31 (variante diferente); oscilação de
    malha semGCI. I27 é baseline sem reposição solar; complementar/justificar interpretação.

## Não repetir trabalho nem confundir evidência com aprovação

-166 testes existentes passaram; líderI29 replay1min e números térmicos reproduzidos.
 Sem novoCFD ou busca global. Checagens novas: solares, escalas e4 replays de carga extra.
 Hipóteses são bem declaradas, mas justificativas e consequências precisam melhorar.
- Reprodutores/JSONs na pasta durável: `independent_checks`, `motor_map_mission_sensitivity`,
 `explanation_scale_checks`, `additional_review_checks`, `continuous_load_sensitivity`.
 Python: `/tmp/tibira_review/review-venv/bin/python` (3.13,pvlib0.16.1).
 Ex.: `PYTHONPATH=src:scripts /tmp/tibira_review/review-venv/bin/python
 /home/hipolito/artifacts/aurora_review_2026-11-26/additional_review_checks.py` no clone.
 Ajustar ROOT nos scripts se mover clone. `build_*review.py` regeneram os4 pareceres.
- Só docs de revisão modificados. Dois JSONs não rastreados preexistentes em
 `entregas/integrado_maxeon1560/entradas_por_executor/{-,independent_checks}.json`
 são efeitos do loader na auditoria inicial; não adicionar a commit/manifest nem apagá-los.
- `rg` indisponível; usar grep/find/Python. Shell exige `require_escalated` por falha
 bwrap `RTM_NEWADDR`; auto-review permitiu. Sem subagentes sem pedido explícito.
- Preservar8nomes, texto curto/fluido, sem código/anexo noPDF e semvídeo por decisões
 prévias. São exceções ao enunciado salvo aceitação docente; não fingir cumprimento.
 Não usar permissões antigas de publicação como autorização para esta revisão.

## Complemento após retomada

- Novo parecer: `docs/REVISAO_CRITERIOS_E_CONCLUSOES_2026-11-26.md`; PDF durável
  `Aurora_Solar_Acceptance_and_Conclusions_Review.pdf`. Todos256 casos do inversor
  reproduzidos: lavagem pedida128 vezes, aceita0; máximo admitido2460,6W/2535,6VA
  após intertravamento/recusa. Verificar rotina atendida, além da lógica de proteção.
- Semana com os mesmos2,29kWh/ciclo assumidos: dia da lavanderia9,40978kWh no banco,
  outros6,86533; média7,22883. Só conta algébrica, sem replaySOC. A/C: IACmáx0,84956
  com2,7kW nominal/sem calor extra; margem388,83W emIAC0,5 e166,36W em0,7.
- Reprodutor `acceptance_checks.py/json`; gerador `build_acceptance_review.py`.
  Report/modelos continuam intactos; nada commitado ou enviado.

## Encerramento e próximo passo

- Revisão solicitada concluída e quatro PDFs entregues. Último PDF:3p/54110bytes;
  extração confirmou conteúdo completo e página renderizada foi inspecionada.
- **Falta aplicar as correções**, não produzir de novo os mesmos pareceres. Se o usuário
  pedir implementação, começar pelos pontos1–5 e pela rotina elétrica; reconciliar
  entradas compartilhadas antes de regenerar resultados, figuras e tabela final.
  Não substituir componentes nem afirmar viabilidade somente com alteração de texto.
- Próxima análise útil, se solicitada: uma semana cronológica com geração, usos reais,
  intertravamentos, cargas adiadas e SOC; ainda não feita. Contas semanais acima não
  são esse replay. Não há tarefa, processo ou aprovação pendente nesta sessão.
- Só documentação de revisão foi escrita; nenhum commit/push. O clone e o venv ficam
  em /tmp e podem desaparecer. Cópia durável deste handoff e de todas as evidências:
  `/home/hipolito/artifacts/aurora_review_2026-11-26/`. Se necessário, reclonar o
  snapshot indicado e ajustar ROOT dos reprodutores; não assumir que o remoto é igual.

## Observações da equipe incorporadas em28/11

- Ler `docs/PLANO_CONSOLIDADO_REVISAO_2026-11-28.md`: reúne todos os quatro
  pareceres e11 observações de doisprintsWhatsApp (cópia durável junto dos pareceres).
- Inclui metodologia/fundamentação por seção, pneu/tabela/fonte aplicável, comparação
  de material ainda sem peça definida, gráficosT(I), inversor de tração e limiarSOC.
- “Dia médioBrasil” exige definição; manter casoSãoCarlos prescrito até requisito
  revisto explícito. Vídeo10min conflita com exclusão anterior: pendência de escopo,
  não autorização inferida da captura. Última anotação do carregador está truncada.
- Usuário pediu consolidação do que mudar/porquê/onde; nesta rodada só plano/notas,
  sem alterações em código, configuração, PDF, testes, commit ou publicação.

## Esclarecimentos posteriores de28/11 — prevalecem

- Usuário confirmou: SãoCarlos/21jun correto; discussão de sol/clima variável é só
  para viagemI29. Outra frente analisaCd: não duplicarCFD; receber e propagar dados.
- Revisão bibliográfica: enunciado exige conteúdo breve, não seção separada; integrar
  introdução e fundamentação local, mantendo metodologia distinta.
- Plano consolidado atualizado com9itens de viagem, interfaces da entregaCd, critérios
  e margens. Descoberto estudo antigo emdocs/ROTA_REAL_2026-10-28.md: geografia pode
  ser reaproveitada, resultados não. Executor exige --historico e contémPV1350Wp,
  banco/cargas/interface antigos; caches /home/mhc não localizados nesta sessão.
- Nota antiga registra7511,282km: separar marco7000km da chegadaChuí. Migrar para
  config atual antes de simular; séries devem avançar data/local, preservarSOC/8h.
- Nesta rodada somente plano/handoff alterados; sem download/clima/CFD/testes ou
  alteração técnica, commits ou envio.

## Estado mais recente — reescrita por etapas autorizada em29/11

- Usuário quer finalizar com tratamento humano e ir passo a passo: primeira edição
  de relatorio/relatorio.tex já aplicada no cloneisolado. Não é mais só revisão.
- Ler docs/ETAPA_01_REDACAO_2026-11-29.md. Introdução incorpora revisão breve;
  Metodologia substitui seção bibliográfica. Fontefora dessebloco/cálculosintactos.
- Preview completo41p e recorte2p em artefatos/aurora_review_2026-11-26/etapa_01_redacao;
  fontesantes/depois epatchjuntos. PDFdo repositório aindaoriginal.
- Compilação e inspeção2p feitas; semcitaçõesindefinidas/Overfull. Não rodoucompilar.sh,
  simulações ou testes. Próximobloco proposto:pneus/rodas/freios, depoismotor.
- Outra sessão rodaCAD/CFD: não duplicar nem editar arquivos dessa frente.
- Nada commitado/enviado. Usar plano consolidado como checklist de correções abertas,
  semrepetir promessas e semtratar correções futuras como resultadosobtidos.

## Estado mais recente — etapa2 em29/11 concluída

- Ler docs/ETAPA_02_PNEUS_FREIOS_2026-11-29.md eETAPA_02_ANTES_E_DEPOIS_2026-11-29.md.
  Usuário exige comparaçãoANTES/DEPOISladoalado naspróximasetapas.
- Pneus/rodas/freios reescritos com tabela, catálogoEU e manualoficialE-Ducato2021
  (MY25não confirmado), capacidade porpressão e idealização dosfreios explicada.
- Preview42p e comparação3p emartefatos/aurora_review_2026-11-26/etapa_02_pneus_freios;
  fontes/patchantesdepois/checagensjuntos. PDFrepooriginal, modelos/CFDintactos.
- Próximo:motor/transmissão/controlador/rendimentos, embloco pequeno comcomparação.
  Nenhumcommit/push; fontesregistro+redação no clone/tmp, cópiasduráveisjuntas.
