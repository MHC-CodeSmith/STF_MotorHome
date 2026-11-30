# Revisão independente — passagem de 26/11/2026

**Pedido concluído:** revisar como professor rigoroso o relatório Aurora Solar contra
enunciado, apostila, código e referências de fabricantes. Usuário pediu explicitamente
buscar o código no repositório. Parecer entregue; **nenhuma correção técnica aplicada**.
Novo pedido: preservar contexto antes da compactação. Não implementar/publicar sem pedido.

## Onde retomar

- Repo: https://github.com/MHC-CodeSmith/STF_MotorHome
- Snapshot auditado: `371dfe22a54ca0fcb125492a68b55a4263ae77e3`.
- Clone isolado esparso: `/tmp/tibira_review/STF_MotorHome` (não é a worktree antiga).
- Artefatos duráveis: `/home/hipolito/artifacts/aurora_review_2026-11-26/`.
  `Aurora_Solar_Professor_Style_Review.pdf`: parecer completo, 10 páginas/~5000 palavras,
  matriz dos 35 itens, fontes e prioridades. `independent_checks.json`,
  `mission_replay.json`, `motor_map_mission_sensitivity.json`: evidência numérica.
- Três anexos em `/home/hipolito/.omnigent/codex-native/41bdc74a1116443f59b42cf9b53bc08f/uploads/`:
  `relatorio (2).pdf`, `Apostila_SEM0571_Prof_Cristiano_2025.pdf`,
  `Projeto Sist. Térmicos e Fluídicos 2026 (1).pdf`.
- PDF anexado e `relatorio/relatorio.pdf` são **idênticos**, SHA256
  `960585d464a2366fe278b05e422c43b3544556286f7f25ba5be644985ece85c6`.
- Páginas citadas no parecer são impressas; página PDF = impressa + 1.

## Achados prioritários (não confundir parecer com alterações feitas)

1. **Interface FV→tração não selecionada/demonstrada.** I25/I29 condicionais; piso
   0,38 kW não é especificação comprovada do par carregador/E-Ducato. Sem interface,
   autonomia *solar* de tração é zero; bateria inicial ainda permite deslocamento.
2. **Mapa de eficiência desconectado da missão.** `relatorio/gerar_figuras.py:334`
   gera perdas; `src/motorhome/reconciliacao.py:15` usa bateria→roda constante 0,90.
   Aplicando o próprio mapa, i=10, r=0,372 m, redutor0,97, inversor **assumido**0,98,
   auxiliares700W: ηmotor20,5/40/80=69,84/76,05/84,49%; consumo0,25572/0,27902/
   0,45667 kWh/km vs baseline0,19759/0,22756/0,40848. Mesma política18h/20,5kmh:
   **281,7528 dias**. Mínimo de consumo desse mapa23,5115kmh; replay279,7736dias.
   É sensibilidade de coerência, NÃO previsão real nem reotimização global.
3. **I35 compara temperaturas diferentes.** p30 chama65°C limite de entrada do
   inversor, mas `relatorio/gerar_complementos_termicos.py:57` limita entrada QUENTE
   do radiador. Para radiador→inversor→motor, entrada inversor é saída FRIA:
   66,844/55,119°C (22,874kW); com redutor78,095/63,217°C (29,024kW).
   UA para saída fria≤65°C ≈690/939W/K;1093/1952W/K limitam entrada quente.
   Confirmar ordem real do circuito; isto não aprova temperaturas de junção/bobina.
4. **CFD sem deck alto:** Cd0,5555 vs referência Fiat histórica0,31 (2006; variante
   diferente, NÃO substituir automaticamente). Com deck0,6215. Inspecionados
   `entregas/aero_equipado1540/familia_gci/resumo_gci.json` e `case/system/fvSchemes`:
   primeira ordem upwind; y+ casco fino5,88–1321,68/média304,60. Malhas oscilatórias,
   sem GCI/incerteza estabelecida. NÃO houve nova execução CFD.
5. **I27 exclui reposição solar:**68,6kWh/347,2km e307,2km em8h corretos no modelo,
   mas complementar máximo diário integrado com solar e SOC final30%.
6. **CAD/CG:** `relatorio/montagem_cad.py:37` sobe119,1kg de US5000 em0,320m;
   `integracao/inventario_massas.csv` mantém z antigo. CG_z0,941535m reproduzido;
   só essa mudança dá +0,009427m →0,950962m. Relatório reconhece efeito isolado,
   mas resumo continua antigo. Massa total4042,78263kg correta; margem207,21737kg.

## Complemento solicitado após a revisão — concluído

- Usuário pediu aprofundar a avaliação das hipóteses, justificativas e explicações.
  Parecer adicional: `docs/REVISAO_HIPOTESES_E_EXPLICACOES_2026-11-26.md`;
  PDF/Markdown duráveis: `Aurora_Solar_Hypotheses_and_Explanation_Review.*` na pasta
  de artefatos acima; gerador `build_explanation_review.py`. Cerca de 6700 palavras,
  avaliação por seção, distinção entre hipótese declarada/justificada, oito exemplos
  de redação em português e 18 perguntas para defesa. Sem nova nota oficial.
- Escalas calculadas (`explanation_scale_checks.json`): cabine C/UA=0,849h;
  mangueira20mm a31,85L/min →v1,690m/s/Re23656 com propriedades assumidas;
  difusão térmica freio5s≈8,48mm e calor rejeitado≈0,70% no pulso auditado.
  Não são dados medidos ou validação física. Sem nova execução CFD ou testes gerais.
- Conclusão pedagógica: o relatório identifica hipóteses honestamente, mas precisa
  justificar aplicabilidade e propagar consequências/condicionantes às decisões e
  tabela final. Preservar qualificações já presentes; não acusar ausência geral.
  Nenhuma correção técnica nem publicação autorizada por esse pedido de análise.

## Terceira passada — novos achados concluídos

- Pedido: continuar procurando o que alterar/adicionar. Parecer: `REVISAO_ADICIONAL_INTEGRACAO_2026-11-26.md`;
  artefatos `Aurora_Solar_Additional_Review_Findings.{pdf,md}` e gerador na pasta durável.
- **LG selecionada exclui aplicações móveis:** manual oficial MFL71425659 Rev09,
  família CV9011*C4A, p12. Confirmado visualmente em `/tmp/tibira_review/lg_manual_rev09_p12.png`.
  Extração web OMITE essa frase; NÃO dizer que a revisão nova a retirou. Rev01 também exclui.
  Fonte oficial: https://gscs-b2c.lge.com/open/downloadFile?fileId=oERSXn2h4HplpC687qHZKA .
- Solar tabela2 otimiza orientação por caso: 08–16 usa75°O, demais45°N.
  Com45°N no08–16: portáteis0,26946 vs0,37133kWh; total6,20937 vs6,31124.
  Corrigir qualificação favorável da comparação controlada (já anotada no parecer2).
-539km até reserva inclui solar: bateria88,2kWh sozinha≈446,38km;539km demandam106,50kWh.
- Novo replay5min mesma política18h/20,5kmh/reservas10/20, **carga extra hipotética**
  constante no banco de serviços0/25/50/100W →214,7847/236,7813/263,8021/343,7604dias.
  Não estimativaOEM, nem reotimização;18Wdo inversor já constam no baseline.
- Água inventário85L tanque+15L boiler vsoperação100Llimpa semestado separado;
  lavagem60+68,8=128,8L e cinza54+68,8=122,8L exigem serviços intermediários.
  Replay sanitário antigo já faz paradaextra, semenergia recalculada nempostos provados.
- Armário444W/145m³h precisa caminho de calor/ar consistente com100Wequip e62m³hnoHVAC.
  Reserva100mminversor existe; não confundir2mm AO envelope com2mm À carcaça.
  Viga lateral começa z0,930 e reserva vai0,945:15mmintrusão na reserva; testeantigo sóequipamentos.
- Reprodução durável: `additional_review_checks.py/json`, `continuous_load_sensitivity.py/json`.
  Não alteraram entradas/recibos/códigofísico; semnovoCFD,buscaglobal,testesgerais,pushoucommit.

## Conferências já feitas — não repetir sem mudança relevante

- **166 testes existentes passaram**,18 módulos numéricos;8 avisos pvlib/Pandas.
  Não rodou suite inteira299 nem busca inteira2784+294 candidatos.
- Replay líder I29 a1min:20,5km/h,18h,reservas10/20%,**214,7555556dias**;
  resíduo−1,91e−9kWh. Código `scripts/fechar_i29_velocidade.py`: `preparar(1)` e
  `avaliar((18.,20.5,(.1,.2)))` com `_CTX` inicializado.
- Forças/potências: Fr475,75385N;40km/h Fa204,8448N/Pb9,10245kW;
  80km/h Fa819,3792N/Pb32,67859kW.4,39442/2,44809km/kWh.
- Freio96×32/dt0,01:297,81594°C; energia cinética1,617113MJ;
  468,271kJ em um disco dianteiro; anel aquecido5,13914kg (duas placas8mm).
- Bateria20/80kW:10666,3446/2720,8940s;25,8705/31,9663°C finais.
- Bomba31,85099L/min/71,62575kPa;96W elétricos/38,0225W hidráulicos.
- Cabine CFD é complemento reiniciado300s/contornos fixos derivados da zona única;
  não valida independentemente evolução matinal. I30 campo angular uniforme é radial.
- Comparáveis primários: Ford E-Transit89kWh/143mi≈230km (razão38,7kWh/100km);
  eSprinter28–34,5kWh/100kmWLTP; Fiat SK4250kg26,2–27,3WLTP; condições diferentes.
  Stella Vita730km usa bateria cheia+sol, não solar diário puro. Links no parecer.

## Execução e decisões preservadas

- Python auditoria: `/tmp/tibira_review/review-venv/bin/python` (3.13;pvlib0.16.1).
  Reprodução local: `PYTHONPATH=src:scripts /tmp/tibira_review/review-venv/bin/python
  /home/hipolito/artifacts/aurora_review_2026-11-26/independent_checks.py` a partir do
  clone (script fixa ROOT nesse clone; ajustar se mover).
- `build_review.py` preservado nos artefatos regenera PDF. Notas não foram commitadas
  nem enviadas. Fontes técnicas rastreadas ficaram intactas antes desta nota.
- Importar `carregar_configuracao` grava recibos: dois JSONs não rastreados em
  `entregas/integrado_maxeon1560/entradas_por_executor/{-,independent_checks}.json`
  são efeitos da auditoria isolada, não correções físicas. Não registrar novos manifests.
- `rg` indisponível; usar grep/find/Python. Terminal exige `require_escalated` porque
  sandbox bwrap falha antes do comando (`RTM_NEWADDR`). Escalações autorizadas passaram.
- Preservar escolhas anteriores: PDF sem código/listagens e sem vídeo, oito nomes;
  diferem do enunciado escrito, salvo aceitação docente. Código existe no repo.
- Não se passar pelo professor real. Nota7/10 foi ilustrativa, sem rubrica oficial.
  Usuário recebeu parecer, resultados e prioridades; revisão está concluída.
