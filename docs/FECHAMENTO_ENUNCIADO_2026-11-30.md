# Fechamento editorial contra o enunciado — 30/11/2026

O usuário rejeitou a ausência de seção identificável de revisão bibliográfica e a
explicação insuficiente de I29. A estrutura foi corrigida, sem inventar novas
simulações ou transformar hipóteses em dados OEM. Enunciado recém-anexado relido:
texto idêntico ao arquivado; SHA256 consta no recibo de auditoria.

## O que mudou
- Seção2, revisão bibliográfica: Arrow/EVolve/Stella, comparação crítica e tecnologias
  de geração/armazenamento, propulsão e térmica; referências primárias novas.
- Metodologia: quadro com condições comuns e exceções explícitas do enunciado.
- Seção5: viagem de7000km; mapa do percurso7511,3km, formulação, grade2784+294,
  curva da busca, perfil diário, quadro energético e interpretação de clima.
- Seção6:35respostas com links/páginas do desenvolvimento; conclusão reescrita.
- Fonte `revisao_bibliografica.tex`; `viagem_7000.tex`; `explicar_missao.py` gera
  mapa, curva e macros a partir dos resultados existentes. Não altera modelo/YAML.

## Resultados explicados, sem nova previsão inventada
20,5km/h em movimento,18–02h permitidas,214,75556dias até7000km no dia prescrito
repetido.341,4634h ao volante,200,5279dias equivalentes parado; média32,5952km/dia.
Depois da primeira reserva:30,6355km/dia,1,4944h/dia. Potência do motor3,1088kW,
bateria4,0506kW. Mínimo analítico20,6904km/h orienta a busca, sem provar ótimo global.
Balanço:112,4iniciais+3114,6045FV=1383,1304tração+1552,4304serviços+
227,0812perdas+34,8952cortes+29,4673finais; resíduo−1,91e−9kWh.
Geografia mantém os resultados anteriores:147,8dias/7000km,156,8dias/Chuí em céu
limpo; ERA5 falha em125,2dias/3618km. Falha não é chegada nem inviabilidade global.

## Conferência de conteúdo
Página é a impressa no relatório; o PDF tem a capa adicional. Presença de resposta
não significa certificação de instalação ou confirmação de dados não publicados.

| Item | Página | Evidência conferida |
|---|---:|---|
|1|7|Nome e conceito Aurora Solar.|
|2|7|Pneus/rodas: dimensão, pressão, aro, capacidade e tabela de referência.|
|3|8|Freios: referência geométrica, material e partições térmicas.|
|4|8|Motor: torque, potência e mapa de eficiência, distinguindo modelo e OEM.|
|5|9|Transmissão: relação e rendimento assumidos, com limites de atribuição.|
|6|10|Baterias: química, capacidades, tensão, dimensões e massa.|
|7|14|Fiação: circuitos, material, bitolas, proteção e rotas.|
|8|10|FV: tecnologia, área, eficiência, quantidade, massa e curvas.|
|9|14|MPPT/inversor/controlador: funções, modelos e eficiências.|
|10|16|Circuitos e componentes de arrefecimento; dimensões não publicadas identificadas.|
|11|17|Climatização, aquecimento e ventilação.|
|12|17|Lubrificação: aplicações, propriedades típicas e perdas.|
|13|17|Interior: mobiliário, banheiro, cozinha, eletrônicos e lavanderia comparável RV.|
|14|20|Suspensão/direção, cargas por eixo e limites da estimativa.|
|15|20|Chassi, cotas e avaliação estrutural.|
|16|20|Carroceria, aberturas e propriedades térmicas.|
|17|21|CAD: três vistas cotadas, montagem, layout e corte.|
|18|23|Massa com passageiros, água e bagagem; CG e eixos.|
|19|24|Área/Cd/CdA e CFD, distinguindo referência histórica e nova média não convergida.|
|20|26|Cr: hipótese, referência de pneu e sensibilidade.|
|21|26|Curvas de forças resistivas versus velocidade.|
|22|27|Curvas de potência resistiva, demanda e tração disponível.|
|23|10|Capacidades em kWh: nominal, útil e reservas.|
|24|28|Custos por componente e provisões tributárias, sem valor fiscal inventado.|
|25|41|Autonomia só solar40/80km/h e curva com velocidade.|
|26|40|Consumo em km/kWh e kWh/km40/80km/h.|
|27|44|Alcance diário SOC30%, velocidade e potência; base e política com solar.|
|28|40|Vmax e aceleração, distinguindo limitador90 e0–100teórico.|
|29|45|Seção própria: mapa,7000/7511km, objetivo/restrições, busca, perfil, energia e clima.|
|30|31|Temperatura dos cabos e campo multidimensional, com curvas de corrente/material.|
|31|34|Cabine fechada ao meio-dia sem passageiros/ar, com campo e balanço.|
|32|34|Climatização33→25°C,1passageiro prescrito e2propostos, regime permanente.|
|33|30|Frenagem30→10m/s em5s,25°C inicial, campo multidimensional.|
|34|36|Bateria em recarga20/80kW e temperatura/SOC.|
|35|38|Bomba/ponto de operação, vazão e perfis de temperatura do radiador.|

## Verificação e escopo
Capa com oito nomes preservada; citações/páginas resolvidas; sem avisos TeX;
PDF<20MB. Registros: `relatorio/dados_revisao/auditoria_fechamento_enunciado.json`,
`memorial_missao.json`; inspeção visual da versão integral e páginas novas ampliadas.
A suíte305testes pertence à revisão numérica anterior; não foi repetida para esta
reorganização. Contas da missão e grade conferidas diretamente, sem nova CFD.
Vídeo e listagens no PDF continuam excluídos pela instrução explícita anterior;
o código completo está no ZIP. Não alegar atendimento literal dessas exigências
originais nem envio por e-mail. Nenhuma publicação/commit/push nesta rodada.
Versão anterior51p preservada em `antes_fechamento_enunciado_2026-11-30/`.

## Complemento pedido: quanto o arrasto reduz o prazo
72replays controladosI29,passo1min,partida18h; velocidade local perto do mínimo
analítico; máximoresíduo1,51e−8kWh. CdA3,016805→2,358202m²:214,7556→209,7778dias,
melhorlocal22,4km/h. Metas−10/−20% sobre novoCdA:207,7854dias23,1km/h e
205,7840dias24,1km/h. A80km/h:457,7507→393,7542dias. Aerodinâmica tem10,157%
da força resistiva nominal a20,5km/h (53,804N contra475,916N de rolamento).
Não demonstra melhorias de CAD nem convergência; conserva FV/massas. Dados em
`relatorio/dados_revisao/sensibilidade_arrasto_viagem.json`, script
`relatorio/sensibilizar_arrasto_viagem.py`. Versão58p anterior preservada em
`antes_sensibilidade_arrasto_2026-11-30/`; versão final agora59p.
