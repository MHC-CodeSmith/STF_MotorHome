# Aurora Solar — critérios de aceitação e coerência das conclusões

Complemento da revisão independente de 26/11/2026. Não é parecer do professor nem nota oficial. Avalia o mesmo relatório de 41 páginas e o código no commit 371dfe22a54ca0fcb125492a68b55a4263ae77e3. Páginas citadas são as impressas. Os três pareceres anteriores continuam válidos; este complemento acrescenta uma verificação do gerenciamento elétrico e transforma hipóteses já discutidas em critérios verificáveis. Nenhum modelo ou resultado oficial foi alterado.

## 1. Achado novo: os casos do inversor verificam recusa de cargas, sem demonstrar toda a rotina

A p. 11 afirma que o inversor é dimensionado pela simultaneidade das cargas CA. O código contém, de fato, uma análise específica: scripts/desenvolver_protecoes_fixacoes.py gera 64 combinações de pedidos em quatro estágios de gerenciamento, totalizando 256 casos. Reproduzi todos os casos e conferi pedidos, aceites, recusas, W e VA contra o CSV arquivado; todos coincidem.

O significado desse resultado precisa ficar explícito. A função alocar_picos admite cargas por prioridade, limita o uso a uma carga classificada como grande por vez e recusa potência desconhecida. A lavadora é solicitada em 128 casos e não é aceita em nenhum. Nos estágios que permitem cargas adiáveis, sua potência indefinida provoca a recusa; nos demais, o próprio estágio bloqueia o uso. Não há potência separada de secagem nessa lista: a funcionalidade da máquina combinada continua sem demonstração de pico.

Quando todas as seis cargas são pedidas no estágio 0, o algoritmo aceita geladeira, tomadas e cooktop: 2460,6 W e 2535,6 VA. Recusa boiler e A/C pelo intertravamento de grandes cargas e recusa lavagem pelo pico desconhecido. Esses também são os máximos admitidos na varredura. A soma dos valores W conhecidos de todas as cargas solicitadas seria 4324,6 W, antes da lavanderia; alguns desses valores são hipóteses de triagem, portanto essa soma não representa uma medição da demanda real.

Não há erro em limitar cargas para respeitar um inversor. A insuficiência está na passagem de uma verificação de proteção para uma conclusão de funcionalidade. O ensaio demonstra o comportamento da lógica sob as hipóteses fornecidas; não demonstra que a máquina consegue operar, que há hardware de intertravamento instalado ou que os consumos rejeitados serão atendidos em outro horário. O resumo arquivado reconhece hardware_control_demonstrated=false.

Mudança proposta na p. 11: “O inversor é avaliado com gerenciamento que admite uma grande carga por vez. A varredura limita a demanda aceita a 2,46 kW; a lavanderia permanece sem admissão por ausência de potência de pico documentada. A execução da rotina depende da definição das cargas e da implementação do gerenciamento.”

Para fechar o ponto, apresentar uma rotina factível com horários, demandas W/VA e partida das cargas selecionadas; indicar quais usos são adiados e como são recuperados. A solução da lavanderia deve primeiro resolver a incompatibilidade de aplicação móvel já identificada nos manuais LG. Trocar o equipamento pode alterar todos esses dados. Não é possível concluir, desta varredura, que se deve obrigatoriamente trocar o inversor.

## 2. Energia semanal não equivale a um dia de lavagem

A Figura 11 já admite o rateio semanal; convém mostrar sua consequência numérica. Mantendo exatamente as energias assumidas no projeto, uma lavagem de 0,29 kWh e uma secagem de 2,00 kWh exigem 2,544 kWh no banco após rendimento de 90%. O rateio diário reserva apenas 0,363 kWh para esses usos.

Transferir esse mesmo ciclo para um dia da semana, mantendo as demais demandas iguais, produz 9,410 kWh nesse dia e 6,865 kWh em cada um dos outros seis. A média continua 7,229 kWh/dia. O dia do ciclo fica 2,181 kWh acima da média. Não se criou consumo novo: alterou-se a distribuição temporal da energia existente.

Esses valores são uma conta algébrica, não um novo replay de SOC, nem prova de violação de reserva. A energia de secagem continua hipotética e a máquina selecionada continua com conflito de aplicação. Eles mostram por que a média é insuficiente para comprovar o atendimento de todos os dias. A próxima verificação útil é uma semana cronológica com geração, demanda, SOC e recuperação das cargas adiadas, e não outra casa decimal na duração da viagem.

## 3. Transformar a hipótese da cortina em critério de projeto

Com duas pessoas e a ventilação de 62 m³/h, o arquivo de I32 fornece 2867,34 W sem proteção e 1112,34 W de ganho pelo para-brisa. No mesmo modelo, a condição térmica é:

Q = 2867,34 − 1112,34(1 − IAC) + Qadicional ≤ capacidade efetiva.

Comparando apenas com os 2700 W nominais, e sem calor adicional, o limite é IAC ≤ 0,850. Esse é um requisito condicional calculado; não é uma propriedade medida da cortina. Com IAC=0,5, a carga é 2311,17 W e sobra 388,83 W. Com IAC=0,7, sobra apenas 166,36 W. Uma capacidade efetiva 14,4% abaixo da nominal consumiria toda a margem do caso IAC=0,5, mesmo antes de outras mudanças no balanço.

Isso melhora a justificativa: o leitor passa a saber qual desempenho precisa ser confirmado e quanta carga adicional cabe no modelo. A margem também precisa absorver eventuais perdas do armário que cheguem ao interior e ainda não estejam nos 100 W de equipamentos. Não adicionar perdas duas vezes nem somar arbitrariamente o ponto de 4 kW do inversor a uma rotina diferente. A capacidade real em 33/25 °C e o IAC real permanecem sem comprovação.

## 4. A tabela final precisa conservar o status de cada resultado

Algumas ressalvas importantes aparecem no corpo e desaparecem na Tabela 20. Isso faz hipóteses parecerem especificações concluídas. A correção pode ser curta, substituindo a redação existente.

| Item | Redação que precisa de qualificação | Informação que deve permanecer na resposta final |
|---|---|---|
| 2–3 | Pneu/pressão e disco de freio como especificações fechadas | Pressões e conjunto de freio são referências a confirmar para a variante; não houve identificação por VIN. |
| 7 | 185 mm² “atende” | Requisito calculado para 382 A e contorno assumido; não seleção OEM validada, nem atendimento permanente a 489 A. |
| 9 e 13 | Inversor e lavanderia selecionados | Potência admitida depende de intertravamento; lavanderia ainda sem pico e com conflito de aplicação do componente. |
| 25 e 29 | Distâncias e duração sem condição imediata | Interface FV→tração hipotética; sem ela os resultados solares de tração não se aplicam. |
| 31 | 49,1 e 50,3 °C lado a lado | Zona única e CFD têm domínios/condições relacionados; proximidade das médias não é validação independente. |
| 32 | A/C atende com cortina | Depende de IAC, capacidade efetiva e fechamento das cargas térmicas internas. |
| 34 | 25,9/32,0 °C como temperatura “da bateria” | São médias de um modelo de dois nós, sem previsão da célula mais quente. |
| 35 | Temperaturas do radiador sem critério | Identificar entrada quente e saída fria; conferir a temperatura no ponto real de entrada do inversor. |

Essa qualificação não exige repetir todas as limitações em cada célula. Uma expressão decisiva, acompanhada de referência à seção, basta. Da mesma forma, manter os 35 itens preenchidos não significa que todos tenham especificação física demonstrada.

## 5. O que a revisão de hipóteses deve cobrar

A avaliação fica mais forte quando cada hipótese importante termina numa consequência verificável. Para o Cr, mostrar efeito sobre consumo e prazo; para o IAC, mostrar o limite necessário; para a interface de carga, indicar qual função fica inviável sem ela; para o gerenciamento, mostrar que a rotina é atendida depois dos adiamentos. Identificar uma hipótese é o primeiro passo, não o encerramento da justificativa.

Uma estrutura curta serve para o memorial: hipótese e motivo; equação e entradas rastreáveis; tendência física observada; critério e margem; limitação que pode alterar a decisão. Faixas exploratórias não são intervalos de confiança. Convergência e fechamento de balanço verificam a solução numérica; adequação ao veículo depende de evidência física e da aplicação correta das condições.

A prioridade continua sendo resolver a arquitetura de carga, a coerência das perdas de propulsão, o critério do radiador, o inventário final e a lavanderia. Este complemento acrescenta à lista a distinção entre cargas recusadas e rotina atendida. Não há necessidade de uma nova campanha CFD para corrigir essa interpretação.

## 6. Evidência e reprodução

Fontes locais: src/motorhome/protecoes.py, scripts/desenvolver_protecoes_fixacoes.py, parametros_resolvidos.json e protecoes_fixacoes/simultaneidade_256.csv do cenário integrado_maxeon1560; i32_protecao_solar/resumo.json e scripts/calcular_i32_protecao_parabrisa.py; cargas canônicas e perfil_habitacao. O enunciado pede memorial, especificações e resultados, mas não fornece pesos oficiais de avaliação. Estes critérios são recomendações de revisão, não uma rubrica inventada dos docentes.

O script acceptance_checks.py e a saída acceptance_checks.json, na pasta de artefatos desta revisão, reproduzem os 256 casos e as contas de margem/energia. Não chamam o loader que grava recibos. Nenhum novo dado de fabricante foi presumido, nenhuma propriedade real foi medida e não houve nova busca global, CFD ou simulação de missão nesta rodada.
