# Etapa2 — pneus, rodas e freios — 29/11/2026

Usuário autorizou prosseguir com pneus/rodas/freios e pediu comparação explícita lado a lado do que era e do que será. Esse formato passa a ser a preferência para as próximas etapas. A etapa1 foi preservada.

Alterações aplicadas no cloneisolado: somente bloco\designsec{Pneus, rodas e freios} emrelatorio/relatorio.tex e suas duas referências bibliográficas(conti/ducatomanual), além do registro de fontes e notas. Não alterou config, componentes, inventário, CAD/CFD ou resultados. Bibliografia do pneu passa a catálogo europeu Continental, não transferência deSKUamericano. Massa16,9kg e artigo04514690000 retirados dessebloco: não são massaOEM; levantamento histórico continua emdocs/PNEUS_E_MASSA.md/catalogo. Raio0,361m de dados antigos continua no trecho de aceleração e deve ser tratado na etapamotor/transmissão, sem fingir que veio da nova fonteEU.

Tabela nova reúne medida225/75R16C, modelo referênciaVanContactA/S121/120R, montagem simples comLI121, rodas4de aço6,5J×16 dentro da faixa6J–7J, diâmetro novo744mm, nominal998/1023kg por pneu, pressõesreferência4,5/5,0bar. Catálogo europeu p176–177(PDF89) fornece capacidade por eixo2380kg/4,5bar e2590kg/5,0bar; não confundir com limiteOEM do eixo/roda ou verificar variante. Comparação nominal1996,9794/2045,8032kg deixa383,0206/544,1968kg nessa triagem, com distribuição lateraligualassumida.

Pressõesagora vêm do manualoficialE-Ducato2021, p210(PDF212), edição603.85.52109/2021, inclusiveAll-Seasons. Continua referência de geraçãoanterior: confirmaçãoMY25 ainda aberta. Não disfarçar como manualMY25 nem oferecer ajuste operacional semetiqueta/documentação.

Freios: separa conjuntoOEMpreservado de Brembo09.D018.11 como referência300×32mm; massa5,1kg é de duas placas anulares8mm/canal16mm idealizados, semcubo/aletas (5,139143kg calculados), não massa comercial. Propriedadesdoartigoferroviário não são caracterizaçãoBrembo. Hipótese70/30 não decorre apenas de∆N; regeneração nos gráficoscontinua sensibilidade. Identificação de peças/VIN permaneceaberta.

Fontes primárias emetapa_02_pneus_freios/fontes/ na pasta durável: continental_europa.pdf(15134143bytes,SHA27fff373c6584e470cdb9d2db56783aa78b224f44675d296f56bf44786a10907) eeducato_manual_2021.pdf(17484195bytes,SHAcaea299495075008ed9d532640c70f7b6b829fd4a16a966c45d29508430a5a18), textos/renders/manifestojuntos; páginasvisualmenteconferidas. Duaslinhasadicionadas a fontes_externas/catalogo.csv, mantendo históricas. Brembo catálogo oficial conferido naweb; nenhum manualcompletoredistribuído no repo.

Artefatos: /home/hipolito/artifacts/aurora_review_2026-11-26/etapa_02_pneus_freios/ . Comparação3pAurora_Solar_Etapa_02_Antes_e_Depois.pdf, ANTES_E_DEPOIS.md (tambémdocs/ETAPA_02_ANTES_E_DEPOIS_2026-11-29.md), builderbuild_comparacao.py, dadoscomparacao_estruturada.json; blocosantes/depoisTeX efontescompletasantes/depois; patchsomenteetapa2etapa02_pneus_freios.patch; checagens.json; previewrelatorio.pdf42p.

Validação: latexmkdireto ao diretório deartefatos retornou0; semcitaçãoindefinida ouOverfull. Extração e inspeção visualpáginas5–7 doPDF ecomparação3p realizadas. Só contasestáticas/geométricas, semnovoteste desimulação. PDF originalrepo mantémSHA960585d464a2366fe278b05e422c43b3544556286f7f25ba5be644985ece85c6. Nenhumcompilar.sh, loader deconfiguração oureceiptnovo. Nenhumcommit/push.

Próximo bloco: motor/transmissão/inversordetração e origem/aplicabilidade dosrendimentos, comantes/depois. Não inventar mapaOEM. Compatibilizar mapa e consumo exige decisão/modelagem própria antes de atualizar missões; não resolver apenas emtexto. Outra sessão executaCAD/CFDaerodinâmico; aguardarCd/Aref/geometria/versionamento epropagarentradaquandoentregue, semduplicaroueditarafrentealheia.
