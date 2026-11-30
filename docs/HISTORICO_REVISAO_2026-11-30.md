> **RETOMADA ATIVA — 30/11, etapa de fechamento:** recálculos concluídos com
> Cd0,47023473324/Aref5,014946338723832;35arquivos/4131linhas no anexo do PDF.
> Dinâmica,8100esforços, freios r-z, I25/I26/I27/I28, I29(2784+294casos),
> 12replays geográficos e envelopes de eixos/aderência reexecutados.305testes
> passaram(8avisos pvlib). I29=209,77778d a22,4km/h, janela18–02h; geo claro
> 144,8d/7000 e153,8d/Chuí;ERA5para125,2d/3662km. I27solar385km a30,8km/h.
> **Suspeita anterior de monitor parcial descartada:** controlDict arquivado
> contém(aurora|pv).*. Reintegração8500:corpo0,44463399+pv0,024477305=
> total0,46911129. Média5000,47023473324 é do CONJUNTO. Não trocar pelo último
> campo nem afirmar convergência. Figuras novas dos campos8500 exportadas.
> **Falta finalizar:** recompilar com anexos/hashes mais recentes; rever páginas,
> gerar amarelo/quadro atualizados; auditoria final/manifestos; copiar fontes e
> refazerZIP duráveis. Prévia anterior123p/7,1MB em entrega/previsao. Biblio foi
> reduzida para footnotesize para evitar página com uma linha. Suíte já passou.
> Corrigida escrita ao importar três verificadores e restaurado snapshot antigo
> SHA455077ebe46b44dbb290ea1449a76a72e0f9354de82d8efb0abdd261300c99d7.
> Config atualSHA762e0fd47adc68fc21d42fb7efb8bfd97bbadbcaeead359508844d432d27e048.
> Autores/deck preservados; nada publicado nesta frente. A outra frente informou
> PR10 atualizado; isso não autoriza publicação das mudanças desta frente.

> **TRABALHO ATIVO:** usuário pediu nova revisão integral, anexo com códigos no PDF,
> adoção da nova CFD como referência única e reexecução dos cálculos. Cenário
> `maxeon1560_cfd_modificado_20261130`, saída `entregas/integrado_maxeon1560_cfd_modificado`.
> Backup59p em `antes_referencia_unica_2026-11-30/` na entrega durável. A informação
> de rodada concluída abaixo é anterior a esse pedido. Deck não deve ser reposicionado.

# Continuidade — revisão integral do Aurora Solar (30/11/2026)

**Estado:** fechamento contra o enunciado concluído após reclamação do usuário.
A revisão bibliográfica voltou a ter seção própria e I29 foi reescrito como seção
principal. Ler primeiro `docs/FECHAMENTO_ENUNCIADO_2026-11-30.md`.
Nova CFD permanece incluída como preliminar não convergida;72replays isolando
CdA acrescentados a pedido do usuário. Não reexecutar solver nem alegar novo Cd validado.

## Escopo e decisões
- Corrigir todo o relatório, destacar mudanças em amarelo e comparar antes/depois.
- Fundamentar hipóteses com fontes primárias e componentes semelhantes; ensaios
  físicos não são pré-requisito para concluir o estudo acadêmico.
- Preservar oito autores, figuras, narrativa fluida; sem vídeo/listagens no PDF,
  conforme usuário/AGENTS.md. Não duplicar a CFD da outra sessão.
- Sem commit/push ou publicação. Autorizações antigas nas notas são históricas.

## Onde está tudo
- Worktree: `/tmp/tibira_review/STF_MotorHome`; base/main na última consulta:
  `371dfe22a54ca0fcb125492a68b55a4263ae77e3`.
- Entrega durável: `/home/hipolito/artifacts/aurora_revisao_integral_2026-11-29/`.
  `Aurora_Solar_Revisado.pdf` (59p, 6794917 bytes),
  `Aurora_Solar_Revisado_Destaques_Amarelos.pdf` (59p, 9035569 bytes),
  `Aurora_Solar_Antes_e_Depois.pdf` (4p) e `Aurora_Solar_Fontes_e_Calculos.zip`.
- `fontes_revisadas/` é cópia completa dos arquivos de trabalho, sem.git, para
  recuperar se /tmp desaparecer. ZIP contém a mesma árvore. Original em
  `Aurora_Solar_Original.pdf`; `antes_etapa_integral/` guarda o estado anterior.
- Fonte principal: `relatorio/relatorio.tex`. O PDF canônico `relatorio.pdf`
  **já é o revisado**; para gerar amarelo, comparar com o original arquivado.
- Dados/recibos novos: `relatorio/dados_revisao/`; fontes em
  `fontes_externas/catalogo.csv`. Manifesto final e logs estão na entrega durável.

## Aplicado e resultados que não precisam ser redescobertos
- Introdução/metodologia e todas as seções revistas; fontes comparáveis Bosch,
  EMRAX, Splendide, Victron, Continental, NEDKAB e experimento LFP publicado.
- Massa 4042,78263kg preservada; CGz 0,941535→0,950962m; eixos1997,122/2045,660kg.
  CG da base é hipótese (42% atrás; altura0,78m), com sensibilidades explicitadas.
- Solar08–16h, orientação comum45°N:6,20937kWh, não6,311. Corrigido gerador/figura.
- Radiador: meta65°C na saída fria/entrada do inversor;55,119°C e UA≈690W/K.
  Com redutor:63,217°C e UA≈939W/K. Meta65°C não é limite OEM Fiat.
- I27 solar: melhor da política fixa29,9km/h,372,5km,SOCfinal30%; não ótimo global.
- 539km até primeira reserva incluem≈18,3kWh solares; só bateria≈446km.
- I29: SãoCarlos repetido214,8dias; céu limpo geográfico≈147,8dias/7000km.
  ERA5 com ciclo semanal interrompe política20,5km/h em≈125,2dias/3618km por
  serviços; carga média:≈124,1dias/3627km. Falha da política não prova inviabilidade
  de todas as gestões. Marco7000km separado dos7511,3km atéChuí.

## Verificação e reprodução
- **305 testes passaram** na revisão numérica anterior,8avisos pvlib;35itens.
  Evolução49p→51p(CFD)→58p(enunciado)→59p(arrasto). Conteúdo integral inspecionado,
  sumário final em uma página; sem avisos TeX.1212anotações (1202linhas+10figuras).
  Não repetida a suíte completa; balanços, grade nominal e72sensibilidades de
  arrasto conferidos diretamente. YAML intacto; resíduo máximo1,51e−8kWh nos novos casos.
  Balanço máximo da viagem:6,42e-9kWh; reservas e≤8h/dia conferidas.
- Python: `/tmp/tibira_review/review-venv/bin/python`; na raiz:
  `PYTHONPATH=src:scripts <python> -m pytest -q`.
- `<python> relatorio/revisar_calculos.py`; depois
  `<python> relatorio/revisar_viagem.py --cache relatorio/dados_revisao/clima`
  e `<python> relatorio/apresentar_viagem.py`.14cachesERA5 gzip,URLs/hashes
  preservados: reprodução sem rede. Não usar simulador histórico de outra arquitetura.
- Compilar em `relatorio/`: `latexmk -pdf -interaction=nonstopmode -halt-on-error relatorio.tex`.
  `compilar.sh` também incorpora correções por último; PYTHON seleciona ambiente.
  `gerar_entrega_revisada.py --original ORIGINAL --revisado NOVO --destino PASTA`
  gera amarelo/quadro (PyMuPDF/ReportLab). Logs/hashes finais em `manifesto_entrega.json`.
- YAML intacto: SHA047c725c8f26f5dbf4c824aaffeb92d09272f12a4e5e181e5e059c5eb3a4396b.
  Não remover recibos antigos não rastreados `-.json`/`independent_checks.json`.

## O que permanece aberto no projeto
Novos Cd/Aref/CdA foram recebidos, auditados e incluídos sem substituir a base
energética: ambos não convergidos. Propagação nominal a dinâmica/energia/I25/I27/I29
depende de substituto tecnicamente justificado; não é execução pendente desta entrega.
InterfaceCCS2 de0,38kW segue idealizada; EVSE6A/230V é comparação CA. LavanderiaRV
é comparação funcional, sem consumo LG transplantado nem seleção fictícia: reserva73kg.
Invasão15mm da viga no espaço de serviço do inversor requer detalhamento; eixos/ancoragens
OEM e rotina elétrica/sanitária completa continuam condições de integração. Estão
explicitadas no relatório, sem exigir ensaios físicos nem alegar construção aprovada.

## Complemento CFD recebido e concluído nesta rodada
- Carroceria modificada sem/com painéis:Cd0,4056232132/0,47023473324;
  Aref5,014946338723832m²;CdA2,03417864794/2,35820195380m²;+15,92895%.
  Médias iterativas500/650 após150upwind, não médias físicas. Ambos falham
  nos resíduos; amplitudes últimas50:0,64345/1,33103%. Nenhum Cd validado.
- `relatorio/revisar_cfd_preliminar.py` reproduz tabela/figura e verifica CSV
  contra coefficient.dat e resíduos contra excertos de logs originais.
  Evidências pequenas, hashes e dicionários em `dados_revisao/cfd_preliminar_2026-11-30/`.
- Fonte externa local `/home/hipolito/stf-aero-review`, lane sessão
  `cd3935d2b3d0495f8cfb801cdf9b6491`; nenhum caso/solver da outra frente alterado.
- Base energéticaCdA≈3,017m² conservada, sem nova autonomia prometida.
  Versão anterior entregue preservada em `antes_cfd_preliminar_2026-11-30/`.
  PDF amarelo/quadro, cópia durável e ZIP atualizados; sem commit/push.

## Fechamento do enunciado após cobrança do usuário
- `relatorio/revisao_bibliografica.tex`: seção2, PDF4–5; Arrow/Vegini/Stella,
  IEA PVPS e fundamentos. A revisão51p havia diluído a seção e foi corrigida.
- `relatorio/viagem_7000.tex`: seção5, PDF46–53; rota, restrições, busca,
  perfil, balanço e clima. Síntese35itens com links/páginas em PDF54–56.
- `relatorio/explicar_missao.py`: gera mapa e gráfico da busca dos recibos
  existentes; não simula outra missão.2784casos5min+294casos1min, família de
  velocidade constante/janela diária; nunca alegar ótimo global.
-20,5km/h,214,75556dias=341,4634h ao volante+200,5279dias equivalentes parado;
  após primeira reserva30,6355km/dia. Motor3,1088kW,bateria4,0506kW.
  Balanço112,4+3114,6045=1383,1304+1552,4304+227,0812+34,8952+29,4673kWh.
- Anexo original relido, SHA d808110aae47232b4769d42b02401084a83aa7512715a81ab476a1a8d5a76ce0.
  Código no ZIP, sem listagens/vídeo no PDF conforme instrução anterior; isso não
  é alegação de cumprimento literal desses entregáveis do enunciado.
- Versão51p preservada em `antes_fechamento_enunciado_2026-11-30/`.
  PDF limpo/amarelo/quadro e ZIP são agora os da revisão59p, sem publicação.

## Última pergunta do usuário: melhorar arrasto para reduzir meses
- `relatorio/sensibilizar_arrasto_viagem.py`:72replays1min,janela18h fixa,
  busca local de velocidade perto do mínimo analítico; PV/massa/cargas preservados.
  NÃO ótima global/nova CFD. Dados: `dados_revisao/sensibilidade_arrasto_viagem.json`.
- BaseCdA3,016805m²:214,7556dias20,5km/h. CFDpreliminar2,358202m²:
  209,7778dias22,4km/h. Meta−10%:207,7854dias23,1km/h;meta−20%:
  205,7840dias24,1km/h. A80km/h:457,7507→393,7542dias.
- A20,5km/h:53,804Naero,475,916Nrolamento; arrasto10,157%da resistência.
  Melhora ajuda sobretudo em alta velocidade; não resolve meses na política lenta.
- Nova seção5.4, PDF48–49. Nominal não substituído; redução extra é meta,
  não geometria comprovada. Sem painéis perde FV: não usar seu Cd com mesma geração.
- Versão58p preservada em `antes_sensibilidade_arrasto_2026-11-30/`.
  Entrega59p/quadros/fontes sincronizados; nenhum CAD/CFD externo alterado ou push.
