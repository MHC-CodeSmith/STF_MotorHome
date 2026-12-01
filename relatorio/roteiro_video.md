# Roteiro do vídeo — Aurora Solar

Regras do enunciado: vídeo de 8 a 10 min, arquivo < 50 MB e todos os integrantes
aparecendo com tempos semelhantes. Este roteiro acompanha o deck de 22 slides
(visual das aulas, 16:9) e repete as falas das notas de cada slide. Os números são os do
relatório final (PR14, 30/11/2026): viagem do item 29 com o dia claro de 21/06 repetido e,
como teste complementar, com o clima histórico ERA5.

Tempo total previsto: **9:40**. Slides marcados como "pode ser pulado" saem
num seminário de 8 min.

| Integrante | Tempo |
|---|---|
| P1 | 1:55 |
| P2 | 1:15 |
| P3 | 1:10 |
| P4 | 1:10 |
| P5 | 1:35 |
| P6 | 1:20 |
| P7 | 1:15 |

Dica de arquivo: gravar em 720p e exportar em H.264 a ~600 kbit/s (vídeo) + 64 kbit/s
(áudio); 9 min ≈ 45 MB. Exemplo: `ffmpeg -i bruto.mp4 -vf scale=-2:720 -c:v libx264 -b:v 600k -c:a aac -b:a 64k video.mp4`.

---

### O veículo: a base de fábrica, a forma e o arrasto

**1. Aurora Solar** · P1 · 0:20

“Olá, somos o grupo do Aurora Solar. O enunciado pede um motorhome elétrico solar para duas pessoas, com foco em autonomia energética. A pergunta que guia esta apresentação é: dá para atravessar o Brasil, de Belém ao Chuí, só com a energia do sol? Cada um de nós vai mostrar uma parte da resposta.”

**2. Partimos de um furgão elétrico de fábrica e o convertemos para duas pessoas** · P1 · 0:45 · Itens 1, 13 e 18

“Nos inspiramos nas referências do enunciado: o Arrow One e o Vegini Evolve, nacionais, e o Stella Vita, um motorhome solar. Em vez de projetar um veículo do zero, partimos de um furgão elétrico homologado, o Fiat E-Ducato L3H2 de 4250 kg, e o convertemos em motorhome. Assim mantemos o motor, a bateria, os freios e a segurança do fabricante. Dentro, há cama fixa de casal, banheiro com chuveiro, cozinha com indução, frigobar e espaço de lavanderia. Somando cada componente da conversão, o veículo pronto, com duas pessoas, bagagem e 100 litros de água, pesa 4042,8 kg, 207 kg abaixo do peso bruto total permitido.”

**3. Especificações dos sistemas (itens 1 a 16)** · P1 · 0:15 · Itens 1 a 16 · marcas, massas e materiais no relatório

“Aqui estão as especificações pedidas no enunciado, item por item. Destaco os pneus 225/75 R16C, com 4,5 bar na frente e 5,0 bar atrás, a suspensão McPherson na frente e feixe de molas atrás, e o chassi monobloco de 6 m por 2,05 m. Marcas, massas e materiais de cada um estão no relatório.”

**4. A geometria 3D vem do furgão real, com o teto solar por cima** · P3 · 0:20 · Itens 16 e 17 · _no seminário de 8 min, pode ser pulado_

“A carroceria de aço do furgão é mantida. O modelo 3D vem da geometria real do veículo, com os quatro painéis solares no teto. Daqui saem as vistas cotadas e a mesma superfície usada na simulação de escoamento.”

**5. No CFD a 80 km/h, o arrasto do veículo equipado vale CdA = 2,36 m²** · P3 · 0:50 · Item 19

“Para o arrasto, simulamos o escoamento em torno do veículo equipado a 80 km/h no OpenFOAM, com modelo de turbulência k-ômega SST. Em cima, o campo de velocidade; embaixo, a pressão na superfície: a frente concentra a pressão alta e a traseira, a esteira. O resultado é um Cd de 0,470 sobre 5,015 m², ou seja, um CdA de 2,36 m². Esse é o número que todos os outros cálculos usam. Somos honestos sobre o limite: é uma referência preliminar, a média das últimas iterações, sem convergência demonstrada.”


### Quanto custa andar: forças, potência e desempenho

**6. Abaixo de 69 km/h, o pneu custa mais que o ar** · P4 · 0:30 · Itens 20 e 21

“Agora, quanto custa andar. Duas forças freiam o veículo no plano. A resistência ao rolamento vem da deformação dos pneus: com coeficiente de 0,012, são 476 N, constantes. O arrasto cresce com o quadrado da velocidade e só passa o rolamento perto de 69 km/h. A 40 km/h, a força total é de 636 N; a 80 km/h, de 1116 N. Isso já antecipa o resultado da viagem: em baixa velocidade, quase toda a energia vai para o pneu, e não para o ar.”

**7. O motor entrega muito mais do que a estrada pede** · P4 · 0:20 · Itens 4, 5 e 22

“O motor original é síncrono de ímãs permanentes, com 205 kW e 410 N·m de pico e redutor de relação fixa. À esquerda, as curvas de torque, potência e eficiência pela rotação: torque máximo até 4775 rpm e potência constante depois. Como a Fiat não publica o mapa, a eficiência vem de um modelo de perdas, com máximo de 95,5 %. À direita, a potência que a estrada pede fica muito abaixo do que o motor entrega: 24,8 kW a 80 km/h.”

**8. Potência de sobra: quem limita a velocidade é o limitador de 90 km/h** · P4 · 0:20 · Itens 26 e 28

“Com tanta potência, quem limita a velocidade é o limitador de fábrica, de 90 km/h nesta versão. De 0 a 90 km/h, o veículo leva 10,7 s; só no modelo, sem o limitador, o 0 a 100 levaria 12,5 s. Em consumo, são 4,68 km por kWh a 40 km/h e 2,83 a 80 km/h.”


### Energia a bordo, o sol e a viagem de 7000 km

**9. Duas baterias separam a energia da estrada da energia da casa** · P2 · 0:30 · Itens 6, 8, 9 e 23 · a ligação do sol à bateria de tração é hipótese de projeto

“Para a energia, temos duas baterias de lítio-ferro-fosfato. A de tração, de 98 kWh úteis a 400 V, é a original. A casa tem um banco separado de 14,4 kWh a 48 V, com três módulos Pylontech. Os painéis somam 1560 Wp no teto e mais 1600 Wp portáteis, que só montamos com o veículo parado. Controladores MPPT de 99 % e um inversor de 5 kVA a 220 V completam o sistema. Uma ressalva: a ligação que leva o excedente solar para a bateria de tração é uma hipótese de projeto, não um produto homologado.”

**10. Em 21 de junho, o sol de um dia rende 14,5 kWh: sobra para a casa, falta para a estrada** · P5 · 0:25 · Itens 8 e 25 · São Carlos, 21/06, céu limpo

“Em 21 de junho, com céu limpo em São Carlos, o teto e os painéis portáteis geram 14,5 kWh com o veículo parado. A casa consome cerca de 7,2 kWh por dia, então a habitação fica coberta com folga. Mas para mover 4 toneladas, essa energia rende pouco: só com o sol do dia, o veículo anda 59,9 km a 40 km/h, ou 36,2 km a 80 km/h. O gráfico da direita mostra a autonomia em função da velocidade.”

**11. Com a bateria cheia, um dia de estrada rende até 385 km** · P5 · 0:20 · Item 27 · _no seminário de 8 min, pode ser pulado_

“O item 27 pede a maior distância em um dia, terminando com 30 % de bateria. Só com a bateria, são 354 km a 22,5 km/h. Somando o sol do dia, chegamos a 385 km a 30,8 km/h. O gráfico mostra a velocidade e a potência do motor ao longo do dia. A velocidade ótima é baixa porque, como vimos, abaixo de uns 70 km/h quase toda a energia vai para o pneu.”

**12. Belém–Chuí só com sol: cerca de 7 meses, e ir mais rápido atrasa a chegada** · P5 · 0:25 · Item 29 · dia claro de 21/06 repetido · até 8 h/dia, sem recarga externa

“Agora a pergunta central: 7000 km pelo litoral, de Belém ao Chuí, só com a bateria inicial e o sol, no máximo 8 horas por dia. A bateria cheia cobre os primeiros 518 km, em uns três dias. Depois, o ritmo é ditado pelo sol: cerca de 31 km por dia. A melhor velocidade é 22,4 km/h, e a viagem leva 209,8 dias, uns 7 meses. O contraintuitivo: andar mais rápido atrasa a chegada. A 40 km/h seriam 233 dias; a 80 km/h, 394 dias, porque cada quilômetro gasta mais energia.”

**13. Com o clima real do litoral, a viagem também chega ao Chuí** · P5 · 0:25 · Item 29 · clima histórico de 21/06/2025 a 04/02/2026

“Fomos além do enunciado e refizemos a viagem com o clima real do percurso: dados históricos ERA5, com nuvens, a partir de 21 de junho de 2025. Com os portáteis sempre a 45° norte, a bateria da casa chegava à reserva de 20 % em 3662 km. A solução foi de operação: a cada parada, os portáteis ficam na horizontal ou a 45° norte, conforme a data e a latitude, e a casa segue uma rotina de consumo por hora. Assim, os 7000 km saem em 217,9 dias, e o Chuí, a 7511 km pela rota real, chega no dia 228,8. A bateria da casa nunca desce de 37,9 %, sem nenhuma recarga externa. Vale para esse clima histórico, não é garantia para qualquer ano.”


### Térmica: segurança dos componentes e conforto

**14. No cofre do motor, o cabo de 120 mm² passa do limite: o projeto adotou 185 mm²** · P2 · 0:45 · Itens 7 e 30

“Este é um exemplo de simulação que mudou o projeto. Na potência máxima, a corrente de fase do motor é de 489 A. Resolvemos o campo de temperatura na seção do cabo, com condução, convecção natural, radiação, o conduíte e as três fases agrupadas. No cofre do motor, a 382 A, o cabo de 120 mm² chega a 158 °C, acima do limite. Com 185 mm², fica em 118 °C, dentro da meta de 125 °C. Por isso o projeto adota 185 mm².”

**15. Fechado ao meio-dia, sem ar-condicionado, o interior chega a 50 °C** · P6 · 0:30 · Item 31 · veículo fechado, sem passageiros

“O interior foi pensado para duas pessoas, com isolamento de 32 mm nas paredes. Mesmo assim, estacionado ao meio-dia, todo fechado, sem ar-condicionado e sem ninguém dentro, o sol aquece a cabine até 49,1 °C no modelo de zona única. A simulação CFD 3D da cabine dá 50,3 °C em média, o que confirma o modelo simples.”

**16. Uma cortina refletiva no para-brisa faz o ar-condicionado dar conta** · P6 · 0:40 · Itens 11 e 32 · regime permanente, ao meio-dia

“Para manter 25 °C dentro com 33 °C fora, duas pessoas e a renovação de ar necessária para o CO₂, precisamos de 2,87 kW de frio. O aparelho escolhido, um Dometic FreshWell 3000, entrega 2,7 kW: não daria conta. Ao separar a carga, vimos que uma parte grande vinha do sol entrando pelo para-brisa. Com uma cortina refletiva fechada no para-brisa, a carga cai para 2,31 kW, dentro da capacidade do aparelho. Mais uma decisão de projeto que saiu da simulação.”

**17. Na recarga rápida de 80 kW, a bateria sobe só 7 °C** · P7 · 0:25 · Item 34 · modelo térmico de dois nós (bateria e fluido)

“Na recarga da bateria de tração, comparamos carregadores de 20 e 80 kW, de 20 a 80 % de carga, partindo de 25 °C. Usamos um modelo de dois nós, bateria e fluido de arrefecimento. Com 20 kW, a carga leva quase 3 horas e a bateria termina em 25,9 °C. Com 80 kW, leva 45 minutos e termina em 32 °C, ainda longe de qualquer limite. Os parâmetros do pack são estimados, já que a Fiat não os publica.”

**18. Na potência máxima, o radiador rejeita 22,9 kW com uma bomba elétrica de 31,9 L/min** · P7 · 0:30 · Itens 10, 12 e 35 · sem óleo de motor: lubrificação só no redutor

“Por ser elétrico, o veículo não tem óleo de motor; a lubrificação fica no redutor e nas graxas. O motor e o inversor são resfriados por água e glicol. Na potência máxima, eles geram 22,9 kW de calor. À esquerda, o perfil de temperatura no radiador: o fluido entra a 66,8 °C e sai a 55,1 °C. À direita, o cruzamento da curva da bomba com a curva do sistema dá o ponto de operação: 31,9 litros por minuto a 71,6 kPa.”

**19. Na frenagem de 30 para 10 m/s em 5 s, o disco chega a 301 °C** · P1 · 0:15 · Itens 3 e 33 · simulação multidimensional r–z, início a 25 °C

“Nos freios, simulamos o campo de temperatura no disco, em raio e espessura, numa frenagem de 30 para 10 m/s em 5 segundos, partindo de 25 °C. O pico chega a 301 °C. Se o motor regenerar 80 kW, o pico cai para 217 °C.”


### Custo e conclusão

**20. Quanto custa o Aurora Solar** · P1 · 0:20 · Item 24

“Somando o furgão importado, a conversão e todos os equipamentos, com impostos de importação e uma reserva, o custo é de cerca de 794 mil reais, numa faixa de 725 a 888 mil.”

**21. Resumo dos resultados (itens 17 a 35)** · P6 · 0:10 · Itens 17 a 35 · valores do relatório final

“Esta tabela resume os resultados calculados e simulados, do item 17 ao 35, como pede o enunciado. Todos estão detalhados no relatório, com os códigos em anexo.”

**22. O sol sustenta a casa; atravessar o Brasil com ele exige paciência** · P7 · 0:20

“Em resumo: o sol sustenta a habitação com folga, mas para mover 4 toneladas ele rende uns 31 km por dia. Por isso a viagem de 7000 km leva de 7 a 8 meses: 210 dias no dia claro do enunciado e 218 com o clima real, mudando a posição dos portáteis a cada parada. E as simulações mudaram o projeto: o cabo, a cortina e o arrasto. Todos os 35 itens estão no relatório, com os códigos. Obrigado!”
