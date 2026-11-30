# Entrega editável para Overleaf — 30/11/2026

[Baixar Aurora_Solar_Overleaf.zip](../relatorio/Aurora_Solar_Overleaf.zip).
Importar como novo projeto, selecionar **main.tex** e compilar com **pdfLaTeX**.
Sem destaque amarelo. Mantém a organização própria, capa USP, Computer Modern12pt,
referências, figuras, resultados e apêndices da revisão do PR14.

Pacote:123arquivos,8.788.581bytes (~8,8MB):28fontesTeX,54imagens,36códigos,
3arquivos de configuração/índice,LEIA_ME e manifesto. Tudo está dentro do projeto;
os caminhos das listagens foram ajustados para `codigos/`, preservando seus bytes,
nomes de origem exibidos e hashes. Bibliografia no ambiente `thebibliography` em
`main.tex`; não é necessário BibTeX. Sem auxiliares, logs ou PDFs de comparação.

Conferência:ZIP extraído em pasta temporária independente e compilado do zero com
latexmk/pdfLaTeX (TeXLive2023 Debian),sem TEXINPUTS/BIBINPUTS externos. Resultado:
131p,texto idêntico ao relatório limpo,0avisos/overfull e0anotações. Recorder `.fls`
confirmou apenas dependências do pacote ou da distribuição TeX. Manifesto SHA-256
conferido para todos os arquivos. Teste local; não foi criado projeto na conta
Overleaf do usuário. Recibo: `relatorio/dados_revisao/validacao_overleaf.json`.

Reprodução: `python relatorio/empacotar_overleaf.py` após uma compilação válida
com recorder (`relatorio/relatorio.fls`). O pacote é de edição: não inclui as
bibliotecas/dados completos para reexecutar modelos; os números e gráficos são
os já calculados. Não altera resultados, parâmetros, PDF limpo, destaques ou PR12.
Base do conteúdo:commit6fa3c45234436bdce9b4a9c5b30414586c71ede0,PR14.
