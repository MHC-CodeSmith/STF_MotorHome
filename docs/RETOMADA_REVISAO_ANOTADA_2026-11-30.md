> Estado vigente: [RETOMADA_FECHAMENTO_TEXTO_FINAL.md](RETOMADA_FECHAMENTO_TEXTO_FINAL.md).
> Rodada posterior àPR14:136p;40códigos,24excertos;agenda de lavanderia9–12h.
> ReexecuçãoERA5:7000km218,8dias;Chuí230,8dias. Os228,8dias abaixo são históricos.

# Estado mais recente — fechamento solicitado pelo usuário

Continuar por [FECHAMENTO_MONTAGEM_E_CHEGADA_2026-11-30.md](FECHAMENTO_MONTAGEM_E_CHEGADA_2026-11-30.md).
As três seleções foram resolvidas e a operação finalERA5 chega a Chuí228,8dias,
7000km217,9dias,SOCmín37,9%,perfil horário/mesma energia. PDF140p,38códigos.
Registros de131p e interrupção abaixo são da etapa anterior. Mesma PR14,
sem merge adicional nem alteração do PR12/CFD/deck.

---

# Retomada da revisão anotada —30/11/2026

Tarefa: usuário autorizou mergePR13 e atendimento integral às notas transcritas
sobre `relatorio_v2_261130_222322.pdf`. PR13 mesclado em6bdea39; mainCI verde:
https://github.com/MHC-CodeSmith/STF_MotorHome/actions/runs/46527670050 .

Worktree `/tmp/stf-ci-repair`, branch `revisao/anotacoes-relatorio-20261130`.
Identidade Git local MHC-CodeSmith/102363489+MHC-CodeSmith@users.noreply.github.com.
Não alterar PR12/roteiro, geometria do deck, YAML ou resultados válidos. Sem CFD novo.

Feito:69apontamentos rastreados em `docs/ANOTACOES_E_PERGUNTAS_REVISAO_RELATORIO.md`.
Fontes editadas:relatorio.tex,revisao_bibliografica.tex,aerodinamica.tex,viagem_7000.tex,
fundamentacao_matematica.tex; novo apendice_memorias.tex. Geradores de tabelas/legendas
sincronizados. Nova curva0–100 e gráfico diagnósticoERA5 e−10%CdA em
`relatorio/revisar_anotacoes_visuais.py`; recibo JSON em dados_revisao/.

Conferido: recarga dos serviços até100% na missão nominal e geográfica; não existe
meta inferior publicada. Nominal7000/22,4=312,50h (corrigida conclusão). ERA5 nominal
para24/10/2025 05h05–05h10 com20%SOC e9,9216Wh não atendidos; queda do SOC antes,
sem dado de chuva. Curva t90=10,708418s,t100sem limitador=12,534593s,raio0,372m.

Entrega final131p; apêndice técnico p69, códigos p73.36arquivos/4247linhas.
LaTeX sem warnings/referências indefinidas/overfull; páginas e gráficos inspecionados.
9arquivos de macros comparados:143valores numéricos inalterados (só legendas de
valores_i29.tex editadas);454arquivosCFD idênticos. Ver docs/REVISAO_ANOTADA_VALIDACAO.json.
Verificadores somente leitura e Ruff passaram. Código de produção intacto.

Publicação: commit4412ad1ce14cf0f2de23a1e72390a9055ef82eed, autoriaMHC-CodeSmith.
PR14: https://github.com/MHC-CodeSmith/STF_MotorHome/pull/14 . CI da edição
b41e2a2 aprovado:307testes e os dois verificadores passaram. PR13 já mesclado e main verde; PR12 intacto.
Artefatos e ZIP em /home/hipolito/artifacts/aurora_revisao_anotada_2026-11-30/.
Python /tmp/tibira_review/review-venv/bin/python; gerar_anexo_codigos.py após
alterar arquivo listado; compilação dirigida com latexmk -cd -pdf relatorio/relatorio.tex.
Não rodar compilar.sh completo nesta etapa (regenera recibos e modelos).

Pedido posterior: amarelo apenas entre PR13 e PR14. Gerador específico em
relatorio/destacar_revisao_pr13_pr14.py; base6bdea39/PDF SHA286a664d…,
recibo dados_revisao/destaques_pr13_pr14.json. PDF amarelo substituído, sem
acumular destaques: exclui sumário/paginação e filtra texto idêntico deslocado.
PDF limpo continua SHA28aff01f…;131p,222anotações textuais e3bordas de figuras.
Visual conferido; comparação de texto das131p é idêntica ao PDF limpo.

Entrega Overleaf pedida depois:relatorio/Aurora_Solar_Overleaf.zip (8,8MB),
main.tex na raiz;pdfLaTeX.123arquivos/28TeX/54imagens/36códigos;figuras prontas,
sem arquivos externos ao projeto,sem destaques. Extração+compilação isolada
produziu131p com texto idêntico,0avisos. Gerador empacotar_overleaf.py;
recibo dados_revisao/validacao_overleaf.json;docs/ENTREGA_OVERLEAF_2026-11-30.md.
