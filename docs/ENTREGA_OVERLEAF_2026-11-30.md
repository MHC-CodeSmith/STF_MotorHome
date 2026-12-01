# Entrega editável para Overleaf — fechamento de montagem e viagem

[Baixar Aurora_Solar_Overleaf.zip](../relatorio/Aurora_Solar_Overleaf.zip).
Importar como novo projeto, selecionar **main.tex** e compilar com **pdfLaTeX**.
Versão limpa, sem destaques. Mantém a organização própria, capa USP, Computer
Modern 12 pt, referências, figuras, resultados e apêndices da revisão do PR14.

Pacote: **133 arquivos, 9.059.518 bytes** (~9,1 MB): 31 fontes TeX, 56 imagens,
38 códigos, seis arquivos de configuração/índices/resultados, LEIA_ME e manifesto.
Os caminhos das listagens foram ajustados para `codigos/`, preservando os bytes,
nomes de origem exibidos e hashes. Bibliografia no ambiente `thebibliography` em
`main.tex`; não é necessário BibTeX. Sem auxiliares, logs ou PDFs de comparação.

Inclui o fechamento da retenção dos portáteis, seleção dos ventiladores/dutos e
acesso livre do inversor. O caso geográfico final tem rotina horária e chega a
Chuí em 228,8 dias, com 7000 km em 217,9 dias e SOC mínimo dos serviços de 37,9%.
Os arquivos de dados registram as hipóteses e distinguem o caso adotado das
comparações rejeitadas. Não implica ensaio físico nem homologação.

Conferência: ZIP extraído em pasta temporária independente e compilado do zero
com latexmk/pdfLaTeX (TeX Live 2023 Debian), sem TEXINPUTS/BIBINPUTS externos.
Resultado: **140 páginas**, texto idêntico ao relatório limpo página a página,
zero avisos de LaTeX/overfull e zero anotações. O recorder `.fls` confirmou apenas
arquivos do pacote e da distribuição TeX. CRC do ZIP e todos os SHA-256 do
manifesto, incluindo os 38 códigos, conferidos. Teste local; nenhum projeto foi
criado na conta Overleaf do usuário.

Recibo: `relatorio/dados_revisao/validacao_overleaf.json`.
Fontes: commit **58ac3266ce8cfe2ddb3df8a862c419666dfc6481**, PR14.
SHA-256 do ZIP: `689939413f0988aa958f1e3d96e98629095d1fdb37b763a63d60bf4c36471979`.

Reprodução: `python relatorio/empacotar_overleaf.py` após uma compilação válida
com recorder (`relatorio/relatorio.fls`). Este é um pacote editorial: números e
figuras já estão calculados. Recompilar o LaTeX não executa os modelos. Bibliotecas
e dados completos para recalcular permanecem no repositório.
