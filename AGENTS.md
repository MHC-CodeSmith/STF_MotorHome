# Fechamento do texto final após PR14 — vigente
Usuário exige remover recados de revisão e resolver a lacuna de potência da lavanderia.
PR14 já mesclada em11e8bfc. Branchfix/fechamento-texto-final,mesmoworktree.
Usar docs/RETOMADA_FECHAMENTO_TEXTO_FINAL.md;preservar hipóteses e limitações reais.
Não inventar ensaio ou compatibilidade de produto120V com220V. Publicar novaPR
sem mesclá-la sem autorização adicional. Identidade MHC-CodeSmith.

# Fechamento adicional solicitado — vigente em30/11/2026
Usuário exige concluir a seleção/dimensionamento de retenção dos portáteis,
ventilação do armário e acesso ao inversor, e apresentar viagem geográfica que
complete Belém–Chuí. Autorizados ajustes de projeto/operação e recálculos necessários.
Não ocultar falhas nem declarar ensaio/homologação inexistente. Registros e testes
em docs/FECHAMENTO_MONTAGEM_E_CHEGADA_2026-11-30.md. PR12/CFD/deck preservados.

# Revisão por anotações do grupo — 30/11/2026
Usuário autorizou mesclar PR13 e atender integralmente às anotações transcritas
sobre relatorio_v2_261130_222322.pdf. PR13 mesclado em6bdea39. Branch desta rodada:
revisao/anotacoes-relatorio-20261130, worktree/tmp/stf-ci-repair. Checklist em
 docs/ANOTACOES_E_PERGUNTAS_REVISAO_RELATORIO.md. Preservar a referência CFD
preliminar e os cálculos válidos; sem nova campanha CFD, sem alterar PR12/roteiro.
Recarga de serviços usada nos resultados: alvo100%, reserva20% no caso nominal.
Não declarar meta inferior sem reexecutar. Horas ao volante nominal312,50h.

# Identidade dos commits — 30/11/2026
O usuário corrigiu a autoria: usar MHC-CodeSmith, nunca a identidade Murilo herdada
da configuração global. Configuração local: user.name=MHC-CodeSmith;
user.email=102363489+MHC-CodeSmith@users.noreply.github.com.
Não reescrever histórico já publicado em main sem autorização específica.

# Reparo do CI após PR11 — 30/11/2026
Ver docs/REPARO_CI_POS_PR11.md. Regenerar resultados antes de registrar manifestos;
auditorias sem --registrar devem ser somente leitura. PR12/roteiro pertencem à
frente do Victor e ficam fora deste reparo. Cenário CFD do relatório preservado.

# Mesclagem autorizada pelo usuário —30/11/2026
Pedido explícito: "Just merge/accept the PR already and give me the links."
Mesclar o PR11 após enviar a correção de estilo e o anexo atualizado. As restrições
anteriores de não mesclar esta revisão estão revogadas. PR10 continua independente.

# Publicação autorizada pelo usuário — 30/11/2026
O usuário autorizou explicitamente: "You can push it to GitHub."
Publicar a revisão atual na branch revisao/relatorio-final-20261130 e abrir PR
para main. Proibições anteriores de commit/push abaixo são históricas para esta
publicação. Preservar o trabalho CFD da outra frente; não realizar merge em main.

# Ajuste editorial pedido pelo usuário — 30/11/2026, após a edição122p
Remover menções, nota e citação ao relatório de Baratto/Cuca do texto entregue;
redigir a justificativa com voz própria e fontes teóricas pertinentes.
Introdução deve partir da proposta da disciplina e apresentar o Aurora Solar.
Melhorar figura das chapas; acrescentar fotos reais atribuídas e gráficos úteis.
Template recebido por texto e logotipos: fonte Computer Modern, 12 pt e capa
institucional; manter as seções e a organização próprias do relatório. Os nomes
completos da capa seguem o template, com as correções explícitas abaixo; Herick
sem NUSP informado. Não inserir a referência fictícia Silva2024 do exemplo.
Correção explícita: Mateus Alonso, USP13695553; Eduardo Guimarães, USP13679040.
Demais nomes conforme o template mais recente. Sem mudar parâmetros ou reabrir CFD nesta etapa.

# Instruções do usuário — 30/11/2026 (prevalecem sobre histórico abaixo)
Incluir códigos no anexo do próprio PDF, conforme enunciado; a proibição anterior foi revogada.
Adotar uma única referência CFD nova e recalcular os resultados dependentes; não chamar
médias não convergidas de validadas. Cenário do relatório: maxeon1560_cfd_modificado_20261130.
Deck está corretamente montado e sua posição deve ser preservada. Introdução deve explicar
conversão para duas pessoas; ampliar figuras úteis, fotos reais com fontes e didática da apostila.
Sem publicação/commit/push nesta rodada. Oito autores preservados. Vídeo continua fora do escopo.

# Leitura integrada e comparações — estado vigente

O relatório deve fluir como texto explicativo, seguindo Cuca: grupos de componentes,
custo e simulações com fenômeno, hipóteses, modelo, figura e interpretação juntos.
Sem listas itemizadas, sem código no PDF. Térmica começa pelos freios. Não confundir
marcar checklist com executar comparação: ver `docs/REVISAO_LEITURA_E_COMPARACOES.md`.
A numeração do enunciado fica nos rótulos e na tabela final, sem ditar a narrativa.

# Instrução editorial vigente — 25/11/2026

O usuário rejeitou o PDF de 85 páginas por ser longo. A versão final deve seguir de perto
a redação do Cuca, inclusive frases aplicáveis, adaptadas com atribuição, sem copiar
resultados de outro projeto. Manter simulações, gráficos e imagens. **Nenhum código ou
anexo de listagens no PDF final**; fontes permanecem no repositório. Vídeo segue excluído.
Conferir todos os PRs e o enunciado, não só o Fael: `docs/AUDITORIA_ENUNCIADO_E_PRS.md`.
Os complementos P7 não mudam massa nem missão: são campos/verificações e requisitos
condicionais, sem fingir instalação de chiller, ventilador ou peças OEM não selecionadas.

# Revisão do relatório em 25/11/2026

Para a continuação mais recente, leia `docs/HANDOFF_PROXIMA_SESSAO.md` e
`docs/AUDITORIA_PR9_REESCRITA.md`. A revisão segue o modelo Cuca; o cenário ativo é
`maxeon1560_independente`, incluindo a cama no inventário e nos resultados derivados.
Os nomes da capa são os oito fornecidos pelo usuário em `relatorio/autores.tex`; preservar
essas grafias. O vídeo foi retirado do escopo por instrução explícita do usuário.
As instruções e cenários anteriores abaixo são históricos quando divergirem desse estado.

# Fechamento e entregáveis (16/11/2026)

O usuário pediu para terminar os 35 itens e o trabalho todo: relatório, slides e roteiro do vídeo estão em `relatorio/` (ver `relatorio/README.md`) e as lacunas fechadas em `docs/FECHAMENTO_35_ITENS.md`. A instrução antiga de não preparar relatório/slides está revogada. Comece por `docs/HANDOFF_PROXIMA_SESSAO.md`.

# Integração1540Wp reproduzida

Ocenário `maxeon1540_independente` está definido no únicoYAML canônico e foi executado pela cadeia `scripts/executar_cenario_integrado.py`. Resultados em `entregas/integrado_maxeon1540/`,CFDequipado em `entregas/aero_equipado1540/`;base1350Wp preservada como comparação,não misturar entradas/saídas. Usar plano atualizado e revisão35;executores históricos não atualizam o projeto ativo. Aprovação humana e interfaceDC continuam não demonstradas. Não reiniciar pesquisa repetitiva nem preparar relatório/slides agora.

# Execução técnica02 ativa

Leia o registro integral das61decisões e `docs/EXECUCAO_TECNICA02.md`. Fonte única: `config/parametros_globais.yaml`, revisão1.1.1-execucao1540. CAD/massa/CG e auxiliares de tração estimados integram os novos modelos. Revisão35atual: `docs/REVISAO_TECNICA_EXECUCAO02.md`. Baseline29defc4 e seus manifestos são históricos; não atualizar seus hashes para mascarar mudança de entradas. Nenhuma aprovação humana final ou interfaceDCfísica demonstrada.

# Instruções gerais para Codex / agentes

Para esta frente, comece por `docs/RETOMADA_TAREFAS.md`: consulte resumos e trechos de textos locais, sem carregar PDFs, ZIPs ou CAD brutos no contexto. Preserve a outra conversa em `/home/mhc/motorhome_solar_codex`; alterações desta frente pertencem à worktree `/home/mhc/motorhome_solar_codex_tarefas`, branch `hub/tarefas-motorhome-com-codex`.

Você está trabalhando no projeto acadêmico **motorhome elétrico solar** do grupo de 7 integrantes. Esta raiz contém o escopo oficial e as regras para qualquer agente. Leia primeiro `docs/HUB_CONTEXT.md`, `docs/dependencias.md`, `docs/marcos_e_revisoes.md`, `docs/PROMPT_INICIAL_CODEX.md` e `docs/fontes_recebidas/`.

## Hierarquia de fontes
1. Enunciado original de 2026: fonte autoritativa dos **requisitos**.
2. `Organizacao_Motorhome_P1_P7.pdf`: fonte autoritativa da **divisão mais recente**, substitui versões antigas no chat.
3. `config/parametros_globais.yaml`: fonte autoritativa dos **parâmetros já aprovados**.
4. Documentação do fabricante/artigos/dados revisados: fontes para os componentes e hipóteses.
5. Repositórios externos: candidatos a adaptar, não resultados finais automaticamente válidos.

## Regras obrigatórias
- Não inventar dados, CAD, resultados CFD, convergência, validação, custo, curva de motor ou licença. Marcar lacunas claramente.
- Trabalhar com unidades do SI e documentar todas as conversões e hipóteses; salvar resultados numéricos com unidade, cenário, data, versão de configuração e script que os reproduz.
- Se precisar de parâmetro ainda não definido, deixar `null`, expor bloqueio, ou testar valores **explicitamente demonstrativos**, jamais publicá-los como resultado do projeto.
- Não modificar `config/parametros_globais.yaml` silenciosamente; quando alterar, registrar motivo e itens afetados em `docs/decisoes.md`.
- Cada item deve ter: teoria, entradas, fontes com URL e data de acesso, método, código, resultados rastreáveis, figuras e validação humana registrada.
- Reaproveitamento: registrar URL, commit/versão, licença, arquivos importados, mudanças realizadas e atribuição em `fontes_externas/catalogo.csv` e na pasta `externos` do item. Respeitar direitos autorais; sem copiar texto de teses integralmente.
- Fornecer script reexecutável que gere cada gráfico/resultado; distinguir resultado estimado, simulado, medido e retirado de fabricante.
- A autonomia de **7000 km (item 29)** usa somente bateria inicial e geração solar, **sem recarga externa**. Máximo de 8 h de condução/dia.
- CFD, freios e cabos exigem resultados de simulação multidimensional de verdade e revisão de malha/contorno/convergência; não substituir CFD por um Cd hipotético sem avisar.
- Colaborar com PRs por responsável e revisão por outro integrante; atualizar o registro de interfaces sempre que entrada compartilhada mudar.

## Estado inicial desta entrega
Repositório é um **scaffold validado**, sem componentes finais nem simulações rodadas. O trabalho subsequente é pesquisa/importação legítima, parametrização, desenvolvimento e validação.
