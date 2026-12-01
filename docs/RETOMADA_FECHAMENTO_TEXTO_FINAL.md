# Fechamento do relatório apósPR14

- Base main11e8bfc(PR14 mesclada);branch`fix/fechamento-texto-final`,
  worktree`/tmp/stf-ci-repair`. AutoriaMHC-CodeSmith. Push autorizado; não mesclar
  a novaPR sem pedido adicional. PR12/vídeo,CFD/deck,YAML/src/scripts preservados.
- Feito: redação factual sem tarefas de revisão; hipóteses/limitações mantidas.
  Retenção,ventilação e acesso resolvidos na rodada anterior e preservados.
  Modelo de lavanderia220V:1500W/PF0,8; sensibilidades1300/2000W;768combinações,
  504patamares,agenda admitida no estágio normal. Splendide120V é comparável,
  não instalação220V. Massa/energia continuam hipóteses explícitas.
- Lavagem9–10h/secagem10–12h dia7,mesma energia semanal. ERA5 reexecutado:
  7000km218,829861dias;Chuí7511,282km230,760417dias(06/02/2026),SOCmín37,8858%,
  zero energia externa/carga não atendida,≤8h/dia. Nominal209,8dias inalterado.
- PDF136p,memórias73,códigos79.40originais/4823linhas;24excertos/4117linhas
  exibidas;13núcleos+3dicionários integrais. Originais completos também noZIP.
- Amarelo somente contraPR14/main11e8bfc,PDFbaseSHA
  bb830b940c9940b97066a420bf12f70790d1bc19aafb1a4f086416c08049ae88.
  Recibo`relatorio/dados_revisao/destaques_fechamento_final.json`;quadro antes/depois.
- Validação:313testes(8avisos externos),Ruff,2verificadores aprovados;LaTeX sem
  warnings/overfull. Evidências históricas restauradas porSHA,não falsificadas;
  manifestos só receberam novo teste:FECHAMENTO_TEXTO_FINAL_MANIFESTOS.json.
- Provas:VALIDACAO_FECHAMENTO_TEXTO_FINAL.json;dados_revisao/potencias_servicos_finais;
  dados_revisao/fechamento_viagem. Artefatos/logs em
  /home/hipolito/artifacts/aurora_fechamento_texto_final/.
- Python:/tmp/tibira_review/review-venv/bin/python.
  Compilar:python relatorio/gerar_anexo_codigos.py;latexmk -cd -pdf
  -interaction=nonstopmode -halt-on-error relatorio/relatorio.tex.
  Não rodar compilar.sh para edição. Exportar:python relatorio/empacotar_overleaf.py.
- ZIP final161arquivos/9178767bytes,fonte13ad118. Compilado isoladamente:136p,
  texto idêntico,0warnings/anotações;40originais e24excertos comSHA conferido.
  Recibo:dados_revisao/validacao_overleaf.json. Publicado:PR15
  https://github.com/MHC-CodeSmith/STF_MotorHome/pull/15 . Sem merge adicional.
  CI acompanhar peloPR;313testes e auditorias locais aprovados.
  Trabalho solicitado concluído;nenhum novo recálculo necessário.
