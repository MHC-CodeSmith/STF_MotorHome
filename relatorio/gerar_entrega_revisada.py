"""Gera PDF com destaques e quadro antes/depois sem alterar o original.

Compara palavras do PDF submetido com o PDF revisado, ignorando cabeçalhos e
paginação. Amarelo indica texto novo/substituído; bordas amarelas indicam figuras
novas/regeneradas. O quadro separado registra também exclusões e seus motivos.
"""
import argparse
import difflib
import hashlib
import html
import json
import re
from collections import defaultdict
from pathlib import Path

import pymupdf as fitz
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import landscape,A4
from reportlab.lib.styles import ParagraphStyle,getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle

CHANGES=[
 ('Capa, tipografia e autoria', 'Capa simples, nomes abreviados e sem os números USP atualizados.', 'Capa institucional com os logotipos enviados, Computer Modern 12pt, nomes completos e números USP informados. Estrutura própria do relatório preservada.', 'Aplicar a apresentação visual do template sem substituir o conteúdo pelos exemplos vazios.'),
 ('Redação e apoio visual', 'Abertura genérica e justificativa apoiada em outro relatório; chapas mostradas soltas ao lado do banco.', 'A introdução parte da proposta da disciplina e apresenta o Aurora Solar. Retiradas a nota e a referência ao outro relatório; justificativa reescrita. Banco mostrado na montagem, duas fotos de fabricante e três novos gráficos de energia e calor.', 'Explicar o projeto com voz própria e figuras relacionadas ao fenômeno e à escolha dos componentes.'),
 ('Introdução, revisão e método', 'Revisão genérica de tecnologias; hipóteses pouco articuladas. Na revisão intermediária, a seção ficou diluída.', 'Seção própria de revisão bibliográfica: Arrow, Vegini, Stella Vita, IEA PVPS e fundamentos térmicos/veiculares; metodologia e tabela dos contornos prescritos.', 'Identificar a revisão no sumário e explicar o que as fontes sustentam nas escolhas, conforme o enunciado e a apostila.'),
 ('Pneus e rodas','Dado de produto norte-americano usado como referência e massa individual implícita.','Catálogo europeu 225/75 R16C 121/120R; tabela com aro, pressão, capacidade e raio equivalente. Pressão de 2021 identificada como referência de geração anterior.','Conferir a função e a aplicação sem transferir dados de outra variante como especificação OEM.'),
 ('Freios','Disco 300×32 mm e massa de 5,1 kg sem explicar completamente a geometria ativa.','OEM preservado; Brembo é referência dimensional. Duas pistas de 8 mm, canal de 16 mm e partições térmica e por eixo explicadas.','Espessura ativa, material e partição determinam o pico; 32 mm não são ferro maciço.'),
 ('Motor e controlador','Mapa autoral podia parecer curva do fabricante; 6608 rpm usavam raio de outra fonte.','Mapa explicitamente ilustrativo; perdas e normalização explicadas, motor/inversor OEM distinguidos dos conversores de serviços. Raio coerente dá cerca de 6418 rpm a 90 km/h.','Potência máxima e eficiência máxima não caracterizam todo o regime de operação.'),
 ('Rendimento e consumo','90% agregados conviviam com mapa sem explicar a ligação.','Mantida referência bateria–roda de 90%; Bosch/EMRAX como comparáveis e sensibilidade do mapa: 209,8 para 274,8 dias na mesma política.','Uma analogia fundamenta ordem de grandeza; não identifica parâmetros do motor Fiat.'),
 ('Geração por agenda','Caso 08–16h usava orientação ótima 75° oeste, enquanto o texto dizia 45° norte.','45° norte nos quatro casos. Caso diurno: portáteis 0,269 e total 6,209 kWh; figura recalculada.','Isolar a influência do horário e não misturar orientação com agenda.'),
 ('Recarga solar da tração','Piso CC de 0,38 kW podia ser interpretado como especificação de equipamento real.','Hipótese mantida como referência idealizada; comparação com EVSE Victron CA de mínimo 6A/230V, com fronteiras e conversões diferentes.','Energia diária disponível não assegura potência instantânea ou compatibilidade da interface.'),
 ('Prioridade e SOC','Regra de liberação de excedentes pouco explícita.','Serviços repostos até 100% antes da alocação à tração; pisos de descarga, mínimo de potência e ausência de histerese separados.','O modelo deve corresponder à explicação do controle efetivamente implementado.'),
 ('Lavanderia','LG doméstica apresentada como escolha para o veículo.','Manual LG exclui uso móvel. Splendide RV/Marine usada como comparação funcional; alimentação 120V e exaustão própria descritas. 73kg permanecem provisão, sem troca fictícia no inventário.','Há solução comercial semelhante, mas suas interfaces e consumos precisam ser respeitados.'),
 ('Simultaneidade','256 casos poderiam sugerir atendimento de todas as cargas.','Lavagem foi recusada em 128/128 solicitações; distinguir proteção por bloqueio de rotina atendida.','Uma carga recusada não foi executada; não afirmar funcionamento completo a partir desse teste.'),
 ('Semana de uso','Lavanderia diluída na média de 7,23 kWh/dia.','Dia comum 6,865 kWh e dia com ciclo 9,410 kWh; replay com pulso semanal da mesma energia.','A mesma energia semanal pode produzir outro mínimo de SOC.'),
 ('Água','100L operacionais e boiler podiam ser somados; dia de lavagem ultrapassava os tanques.','Estado nominal 85L+15L; jornada mínima de lavagem consome 128,8L e produz 122,8L de cinzas. Parada sanitária intermediária prevista.','Conservar massa e não inferir autonomia sanitária de capacidades individuais.'),
 ('Armário e climatização','444W no armário sem caminho de ar definido.','Caminho externo pelo armário, separado da cabine; 145m³/h é requisito térmico para 4kW, não seleção final de ventilador.','Evitar omissão ou dupla contagem de calor e ar de reposição.'),
 ('CAD, acesso e massa','CG não incorporava elevação do banco; layout B descrito como folga de 6mm.','Momentos corrigidos: CGz 0,942 → 0,951m; massa preservada. B tem déficit de 6mm. Espaço de manutenção do inversor é invadido 15mm pela viga.','Usar a montagem final no inventário e distinguir carcaça de envelope de manutenção.'),
 ('Deck e energia','Empate em 884/221km/dia comparava geração FV bruta a consumo no lado da bateria.','Com 90% de conversão: aproximadamente 787/197km/dia, com a nova CFD. Ganho efetivo depende de serviços e agenda.','Comparar energia na mesma fronteira elétrica.'),
 ('Cabo: fonte e corrente','489A podia parecer máximo de todo o mapa; resistência por comprimento não explicitada.','Unidade de R′ em Ω/m, referência SVPWM de alta rotação e transiente concentrado separados do campo permanente multidimensional.','Torque elevado pode exigir corrente alta em baixa rotação; potência sozinha não fornece o máximo de corrente.'),
 ('Cabo: curvas e material','Gráfico principal só em função da bitola.','Novo Tmax(I) e comparação Cu/Al a resistência igual: 185mm² Cu ≈303mm² Al; 1,658/0,819kg de metal por metro.','Comparar a mesma função; igualdade de resistência não é igualdade de ampacidade.'),
 ('Cabine','Proximidade zona única/CFD podia sugerir validação independente.','C=200kJ/K e constante de tempo de 0,85h explicados; CFD de 300s usa contornos derivados do balanço.','Modelos dependentes avaliam coerência e gradientes, não constituem ensaio independente.'),
 ('Ar-condicionado','Margem apenas no IAC central.','Critério IAC≤0,850 sem calor extra; margem em IAC=0,7 é 166W.','Mostrar quanto a hipótese pode mudar a decisão de capacidade.'),
 ('Bateria','Médias dos nós e parâmetros efetivos pouco distinguidos dos dados OEM.','UA nominal, OCV, capacidade equivalente e fronteiras explicitados; cp comparado a experimento LFP publicado; média não é célula mais quente.','Fundamentar a aproximação sem inventar caracterização do pack Fiat.'),
 ('Radiador','Meta de 65°C aplicada à entrada quente do radiador: UA≥1093W/K, ou 1952 com redutor.','Meta na saída fria/entrada do inversor: UA≥690W/K; com redutor, 939W/K. Referência EMRAX de 50°C ilustra dependência do limite do componente.','A aceitação deve usar o ponto correto da sequência hidráulica; 65°C não é limite OEM universal.'),
 ('Autonomia diária I27','Somente descarga inicial de 68,6kWh até SOC30%.','Base sem solar preservada; política com captação no meio do dia alcança 385,0km a 30,8km/h, SOC final cerca de 30,0%.','Acrescentar o efeito da geração sem impor a I27 as oito horas exclusivas de I29 ou alegar ótimo global.'),
 ('Primeira reserva','539km atribuídos à bateria inicial.','539km incluem aproximadamente 18,3kWh solares; bateria inicial acima da reserva sustenta cerca de 446km.','Atribuir corretamente a origem da energia sem apagar um resultado de trajetória válido.'),
 ('Viagem I29: memorial', '214,8 dias com repetição do inverno claro de São Carlos e explicação resumida da busca.', 'Seção própria com mapa Belém–Chuí, estados/restrições, grade de velocidades/partidas, curva da busca e balanço. 312,50h ao volante e 196,76dias equivalentes parado. Distinção entre 7000km e 7511,3km até Chuí.', 'Explicar por que minimizar o calendário exige considerar a espera por geração, além das oito horas de condução.'),
 ('Viagem: geografia e clima', 'Prazo idealizado podia ser lido como previsão da expedição.', 'Local/data variáveis em 14 nós: céu limpo alcança 7000km em 144,8dias e Chuí em 153,8; ERA5 interrompe a política de22,4km/h perto de125dias/3662km. Ciclo semanal e média comparados.', 'Separar resposta no dia prescrito, chegada efetiva e falha da política histórica; a busca declarada não prova ótimo global.'),
 ('Custo, síntese e conclusão', 'Estimativas, reservas e resultados podiam parecer especificação de construção pronta.', 'Tributos e montagem como provisões; tabela dos 35 itens com página e ligação ao memorial; conclusão reúne respostas e condições determinantes.', 'Permitir encontrar cada exigência e concluir a partir dos cálculos, sem inventar especificações ou validação física.'),
 ('Arrasto e prazo I29','Duração da viagem sem isolar o efeito do novo CdA.','Sensibilidade controlada:3,017→2,358m² reduz214,8→209,8dias, com melhor velocidade local22,4km/h. Meta adicional−20% leva205,8dias; a80km/h,457,8→393,8dias.','A mesma redução pesa menos na condução lenta, dominada pelo rolamento; preservar FV e tratar novas metas como hipóteses, sem inventar geometria.'),
 ('Códigos e formulação','Códigos só no pacote externo, sem atender literalmente ao anexo solicitado.','Anexo no próprio PDF com36 arquivos e 4247 linhas, caminhos/hashes e índice por item; equações de Fourier, Newton, resistências, NUT e perdas hidráulicas relacionadas à apostila.','Atender ao enunciado e permitir conferir a implementação dos modelos.'),
 ('Introdução e imagens','Conversão e equipamentos pouco situados na abertura; trechos finais densos.','Visão geral para duas pessoas, fontes dos comparáveis e fotos reais Pylontech/Splendide; deck preservado na posição do CAD.','Explicar o sistema projetado e suas escolhas, com evidências visuais atribuídas.'),
 ('Aerodinâmica nova','Nova campanha ainda não constava do relatório; energia baseada na configuração histórica.','Incluídos comparação Fiat (0,31), justificativa própria de adoção preliminar, tabela e históricos auditados: Cd 0,4056/0,4702 sem/com painéis, Aref comum 5,01495m² e aumento preliminar de 15,9%. Ambos falham nos critérios de convergência. Par Cd/Aref adotado em dinâmica, freios, consumo e missão; contornos, forças por superfície e campos da iteração8500 explicados.','Distinguir médias iterativas de médias físicas e comparar CdA quando Aref muda; valores preliminares não autorizam prometer nova autonomia.'),
]


ANNOTATED_CHANGES=[
 ('Introdução e objetivos','Abertura extensa e repetição de condições nos objetivos.','Problema da disciplina, escolha da base e pergunta energética na abertura; objetivos concentrados no que será avaliado.','Separar propósito de método e hipóteses.'),
 ('Bibliografia e metodologia','Siglas e dados apareciam antes de sua utilidade para o Aurora.','IEA PVPS e MPPT explicados; referências ligadas às decisões; exemplos condensados e subtítulos temáticos. Contornos gerais e exceções distinguidos.','Mostrar o que cada fonte ajudou a decidir.'),
 ('Escolhas e hipóteses','Quadro misturava escolhas e alternativas; ressalvas dos pneus repetidas.','Quadro Sistema/Escolha/Critério; compatibilidade concentrada em nota; 70/30 justificado como hipótese térmica, separado da carga dinâmica.','Tornar a seleção legível e delimitar sua validade.'),
 ('Motor e eficiência','O mapa ilustrativo podia obscurecer qual rendimento alimentava a viagem.','Legenda e texto identificam90% bateria–rodas; mapa separado como sensibilidade209,8→274,8dias na mesma política. Picos publicados, rotação calculada e hipóteses distinguidos.','Não tratar um mapa autoral como dado Fiat nem multiplicar novamente a eficiência agregada.'),
 ('Varreduras324/144,81 e36','Resultados citavam números de casos sem formação da grade.','Entradas, níveis, combinações e parâmetros fixos explicitados nas análises elétrica, de cargas por eixo e aceleração.','Permitir interpretar a causa das faixas calculadas.'),
 ('Fluxo de recarga','Prioridade e limiar pouco explicados.','Demanda→reposição dos serviços até100%→excedente à tração parada.0,38kW na saída equivale a0,422kW de excedente na entrada a90%.','Separar potência, energia, piso de descarga e meta de recarga.'),
 ('Água e equipamentos','Capacidade, volume inicial e consumo estavam condensados no texto.','Tabela distingue85L no tanque+15L no boiler; cinza/cassete inicialmente vazios;60L/dia,68,8L/ciclo e parada sanitária intermediária. Critérios/dados/hipóteses do interior em quadro.','Evitar duplicar água e confundir capacidade com autonomia.'),
 ('Montagem e arrefecimento','Detalhes extensos escondiam pendências de instalação.','Retenção dimensionada com cintasLC1000,trilhos71206/KERL1000 e contraplacas;48casos de força. Dois4418N e dutos200mm selecionados por curva/rede. Inversor rebaixado25mm, com100mm livres e10mm adicionais.','Fechar componentes e cálculos com fonte e geometria, distinguindo resistência local de ensaio/homologação da carroceria.'),
 ('Parede e aerodinâmica','UA e contornos CFD concentrados em parágrafos; redação de histórico de revisão.','UA de camadas, áreas, vidros e pontes explicado. CFD abre pelo CdA2,358202m² preliminar; parâmetros em tabela; médias, amplitude e resíduos orientados; limitações reunidas.','Relacionar entradas às grandezas usadas nos modelos e preservar a não convergência.'),
 ('Gráficos de desempenho','Aceleração só desenhada até90km/h; consumo com muitas variações no corpo.','0–100 desenhado, com extensão teórica tracejada após90; consumo mostra referência e−10%CdA com as demais entradas fixas. Varredura completa no apêndice.','Responder diretamente às perguntas marcadas, sem alterar o desempenho calculado.'),
 ('Item29: política e interrupção','Dúvida sobre mudança da meta de recarga e significado do fim ERA5.','Recarga dos serviços até100% confirmada. A regra final0°/45°N por calendário com perfil horário completa7000km em217,9dias eChuí7511,3km em228,8dias sobERA5;SOCmín37,9%,0demanda nãoatendida,8h/dia. Política fixa rejeitada preservada como comparação.','Explicar o que foi de fato executado, sem atribuir falha à chuva sem dados.'),
 ('Item29: horas e apresentação','Conclusão dizia341,46h, contra312,50h no corpo.','Conclusão usa a mesma macro:7000/22,4=312,50h;313h arredondadas. Comparação22,4/40/80 preservada; busca do horário resumida; derivação no apêndice.','Corrigir a divergência e distinguir horas de condução do calendário de209,8dias.'),
 ('Anexos e rastreabilidade','Memórias de montagem ocupavam o corpo; códigos de35arquivos.','Apêndice técnico para cotas e contas; anexo de38arquivos e4579linhas inclui os cálculos de fechamento e da chegada. Checklist dos69apontamentos acompanha as fontes.','Manter todo o conteúdo técnico acessível, com uma leitura principal mais direta.')]


FINAL_CHANGES = [
 ('Redação final e hipóteses', 'Persistiam frases de tarefa futura e de revisão em objetivos, seleção de componentes e aerodinâmica.', 'Texto factual: decisões adotadas, origem dos dados e alcance das hipóteses. Não se atribuem ensaios, compatibilidade OEM ou convergência não demonstrados.', 'Entregar um memorial conclusivo sem apagar as condições de validade dos cálculos.'),
 ('Lavanderia: potência e agenda', 'Faltava envelope de potência; o teste histórico bloqueava todas as solicitações de lavagem.', 'Modelo funcional de220V:1500W/1875VA; sensibilidades1300/2000W.768combinações e504patamares da agenda. Todas as cargas programadas são admitidas no estágio normal. Lavagem9–10h e secagem10–12h no dia7.', 'Separar o atendimento efetivo da rotina da proteção por intertravamento. O comparávelRV120V fundamenta a ordem de grandeza, sem ser declarado instalado em220V.'),
 ('Viagem geográfica ERA5', 'Perfil horário com lavanderia12–15h:7000km em217,9dias eChuí em228,8dias.', 'Mesma energia semanal, agora nas janelas9–12h, sem simultaneidade com grandes cargas. Reexecução:7000km em218,8dias;Chuí7511,3km em230,8dias, em06/02/2026. Reserva mínima de serviços37,9%;nenhuma carga cortada, zero recarga externa.', 'A mudança do horário altera o despacho solar e exige recalcular o calendário; não é apenas uma edição dos números.'),
 ('Síntese e conclusão', 'Frases condicionais sobre instalação e dados dispersos podiam sugerir que o trabalho ainda estava em revisão.', 'Soluções de retenção, ventilação e acesso ao inversor mantidas; síntese e conclusão usam os mesmos resultados calculados. CFD continua explicitamente preliminar, sem ensaio físico reivindicado.', 'Distinguir o fechamento do projeto acadêmico das validações físicas que não foram realizadas.'),
 ('Apêndice de códigos', '38arquivos e4579linhas integrais, com rotinas auxiliares extensas.', '40originais,4823linhas.24arquivos de apoio apresentados com...;4117linhas exibidas.13núcleos numéricos e3dicionáriosCFD integrais. Os40originais completos também acompanham oZIP.', 'Concentrar a leitura nos modelos sem perder os arquivos completos, os caminhos e a rastreabilidadeSHA-256.'),
 ('Comparação em amarelo', 'O PDF marcado comparavaPR13→PR14.', 'Nova marcação parte do PDF limpo de main11e8bfc, apósPR14. Apenas palavras inseridas/substituídas e imagens novas/regeneradas desta rodada; exclusões resumidas neste quadro e no diff.', 'Evitar acumular destaques antigos. A comparação textual ignora cabeçalho, sumário, paginação e passagens apenas deslocadas.')]


def words(doc):
    out=[]
    for p,page in enumerate(doc):
        for w in page.get_text('words',sort=True):
            if w[1]<48 or w[3]>page.rect.height-40:continue
            token=re.sub(r'\s+','',w[4]).casefold()
            out.append((token,p,w))
    return out


def highlight(original,revised,destination):
    old=fitz.open(original);new=fitz.open(revised)
    a,b=words(old),words(new)
    matcher=difflib.SequenceMatcher(None,[w[0] for w in a],[w[0] for w in b],autojunk=False)
    changed=set()
    for tag,_,_,start,end in matcher.get_opcodes():
        if tag in ['replace','insert']:changed.update(range(start,end))
    lines=defaultdict(list)
    for i in sorted(changed):
        _,p,w=b[i];lines[p,w[5],w[6]].append(fitz.Rect(w[:4]))
    blocks=defaultdict(list)
    for (p,block,_),rects in lines.items():
        blocks[p,block].extend(rects)
    for (p,_),rects in blocks.items():
        page=new[p]  # manter a página viva enquanto a anotação é configurada
        annot=page.add_highlight_annot(rects)
        annot.set_colors(stroke=(1,1,0));annot.set_opacity(.38)
        annot.set_info(title='Revisão Aurora Solar',content='Texto novo ou substituído em relação ao PDF original.')
        annot.update()
    images_old=set()
    for page in old:
        for x in page.get_images():
            images_old.add(hashlib.sha256(old.extract_image(x[0])['image']).hexdigest())
    frames=0
    for page in new:
        for x in page.get_images():
            digest=hashlib.sha256(new.extract_image(x[0])['image']).hexdigest()
            if digest in images_old:continue
            for rect in page.get_image_rects(x[0]):
                annot=page.add_rect_annot(rect+(-2,-2,2,2))
                annot.set_colors(stroke=(1,.8,0));annot.set_border(width=2)
                annot.set_info(title='Figura nova ou regenerada',content='Figura alterada; consultar o quadro antes/depois.')
                annot.update();frames+=1
    new.set_metadata({**new.metadata,'subject':'Revisão: alterações textuais em amarelo e figuras alteradas com borda amarela.'})
    new.save(destination,garbage=4,deflate=True)
    return {'changed_words':len(changed),'highlighted_lines':len(lines),'highlight_annotations':len(blocks),'figure_frames':frames,'pages':len(new)}


def comparison(destination, *, annotated=False, base_pages=126, final=False):
    styles=getSampleStyleSheet()
    pdfmetrics.registerFont(TTFont('DejaVuSans','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'))
    style=ParagraphStyle('body',fontName='DejaVuSans',fontSize=8.5,leading=11.5,alignment=TA_LEFT)
    title=ParagraphStyle('title',parent=styles['Title'],fontSize=16,leading=19)
    p=lambda s:Paragraph(html.escape(s),style)
    doc=SimpleDocTemplate(str(destination),pagesize=landscape(A4),leftMargin=1.2*cm,rightMargin=1.2*cm,topMargin=1.3*cm,bottomMargin=1.3*cm)
    story=[Paragraph('Aurora Solar — quadro antes/depois',title),p(f'Revisão do relatório, comparada à edição anterior de{base_pages}p. As páginas das notas seguem a edição de referência; as fontes e o checklist identificam os destinos atuais. As frases resumem as mudanças, sem transcrição literal.' if annotated else 'Revisão de 29–30/11/2026. Comparação com o PDF original de 41 páginas, incluindo ajustes das versões intermediárias. As frases abaixo resumem as mudanças e não são transcrições literais.'),Spacer(1,.35*cm)]
    rows=[[p('Onde'),p('Como estava'),p('Como ficou'),p('Por quê')]]
    rows += [[p(x) for x in row] for row in (FINAL_CHANGES if final else ANNOTATED_CHANGES if annotated else CHANGES)]
    t=Table(rows,colWidths=[3.1*cm,6.1*cm,11.2*cm,6.8*cm],repeatRows=1,hAlign='LEFT')
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#dde6ee')),('BACKGROUND',(2,1),(2,-1),colors.HexColor('#fff5b0')),('VALIGN',(0,0),(-1,-1),'TOP'),('GRID',(0,0),(-1,-1),.3,colors.HexColor('#b6b6b6')),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7)]))
    story.append(t)
    def footer(canvas,doc):
        canvas.setFont('Helvetica',8);canvas.drawString(1.2*cm,.65*cm,'Comparações técnicas; não são ensaios em componentes do projeto.')
        canvas.drawRightString(28.4*cm,.65*cm,str(doc.page))
    doc.build(story,onFirstPage=footer,onLaterPages=footer)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--original',type=Path,required=True)
    parser.add_argument('--anotacoes',action='store_true',help='quadro da revisão anotada contra a edição anterior126p')
    parser.add_argument('--revisado',type=Path,required=True)
    parser.add_argument('--destino',type=Path,required=True)
    args=parser.parse_args();args.destino.mkdir(parents=True,exist_ok=True)
    result=highlight(args.original,args.revisado,args.destino/'Aurora_Solar_Revisado_Destaques_Amarelos.pdf')
    comparison(args.destino/'Aurora_Solar_Antes_e_Depois.pdf',annotated=args.anotacoes)
    result['original_sha256']=hashlib.sha256(args.original.read_bytes()).hexdigest()
    result['revised_sha256']=hashlib.sha256(args.revisado.read_bytes()).hexdigest()
    (args.destino/'verificacao_destaques.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result))


if __name__=='__main__':main()
