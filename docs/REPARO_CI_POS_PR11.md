# Reparo do CI após PR #11 — 30/11/2026

Branch `fix/ci-manifestos-pos-pr11`, worktree `/tmp/stf-ci-repair`,
base main `dcc3531d57c3d726a73f2b6dfff1d58352db9eb0`.
Original em `/tmp/tibira_review/STF_MotorHome` preservado. PR #12/roteiro não alterados.

## Feito
- Reexecutada cadeia integrada completa: 19 comandos, incluindo fechamento I29
  (2784 + 294 candidatos) e replay com `--sem-relatorio`.
- Reexecutados I25 base, fixações e teto Maxeon de desenvolvimento; sete
  comparadores adicionais. Recibo: `entregas/integrado_maxeon1560/reexecucao_pos_pr11.json`.
- Manifestos registrados após os recálculos. Auditorias sem `--registrar` agora
  só leem: resolução de cenário e QA não sobrescrevem snapshots/recibos.
- Parâmetros dos 35 itens apontam ao snapshot histórico imutável; valores/hash
  preservados. I15 atualizado após reexecução das fixações: números idênticos,
  recibo com SHA da configuração atual.
- Anexo sincronizado: 35 arquivos/4136 linhas; PDFs recompilados,126p, anexo p67.
  Texto das páginas1–66 idêntico; só listagens mudaram (p69,84–95).

## Validação
307 testes passaram (8 avisos pvlib/pandas); Ruff0.17.5, estrutura, auditoria e
exemplo térmico sintético passaram.360 verificações integradas e426 de
 desenvolvimento passaram; auditorias preservaram1458arquivos sem escrita.
9macros e454arquivos do cenário CFD atual idênticos ao baseline; nenhum cálculo
ou dado CFD novo. LaTeX final sem avisos/referências indefinidas/overfull.
Prova versionada: `docs/REPARO_CI_POS_PR11_VALIDACAO.json`.

## Publicação
Reparo publicado no commit `c2eec1205d46a77395f2cf1a0897175a8976bbee`, autoria
MHC-CodeSmith. PR: https://github.com/MHC-CodeSmith/STF_MotorHome/pull/13 .
CI remoto do PR13 passou (307 testes, ambos os verificadores). Usuário autorizou
a mesclagem em seguida; PR13 mesclado em main no commit6bdea39a25506bb0ca6d8b0505f3f92d92b28a62.
PR #12 continua intacto.
Autoria local corrigida para MHC-CodeSmith, e-mail
`102363489+MHC-CodeSmith@users.noreply.github.com`; não reescrever main publicada.

## Reprodução e artefatos
Python: `/tmp/tibira_review/review-venv/bin/python` (3.13.15; CI usa3.11).
`PYTHONPATH=src:scripts <python> -m pytest tests -q`;
`MOTORHOME_SCENARIO=maxeon1560_independente PYTHONPATH=src <python> scripts/verificar_cenario_integrado.py`;
`PYTHONPATH=src <python> scripts/verificar_desenvolvimento.py`.
Logs,baseline,JUnit e prova de leitura em
`/home/hipolito/artifacts/stf_ci_reparo_pos_pr11/`.
Checkout esparso:585arquivos recuperados de cópias locais apenas após blob SHA1
igual ao índice Git. Não repetir inventário remoto total com lazy fetch.
