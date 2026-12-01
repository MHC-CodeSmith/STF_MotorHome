"""Inclui no PDF os arquivos de simulação, sem substituir as listagens por links."""
import hashlib
import json
import unicodedata
from pathlib import Path

from excertos_codigos import excerpt

ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'relatorio'
GROUPS=[
 ('Referência e reprodução', [('relatorio/referencia_atual.py','Caminho único dos resultados'),('scripts/recalcular_referencia_unica.py','Cadeia dos recálculos'),('src/motorhome/cenarios.py','Resolução do cenário canônico'),('scripts/executar_openfoam.py','Ambiente local do OpenFOAM')]),
 ('Aerodinâmica — item 19',[(f'relatorio/dados_revisao/cfd_preliminar_2026-11-30/02_modificado_b_com_paineis/high_order/{name}',name) for name in ['controlDict','fvSchemes','fvSolution']]+[('relatorio/auditar_forcas_cfd.py','Integração independente das superfícies'),('relatorio/revisar_cfd_preliminar.py','Médias e critérios de verificação')]),
 ('Solar, consumo, despacho e viagem — itens 25 a 29',[(f'src/motorhome/{name}.py',name) for name in ['solar','reconciliacao','despacho_diario']]+[(f'scripts/{name}.py',name) for name in ['desenvolver_energia_sistemas','desenvolver_despacho_i25','fechar_i29_velocidade','desenvolver_mecanica_termica']]+[('relatorio/revisar_viagem.py','Reconstituição geográfica'),('relatorio/revisar_calculos.py','Hipóteses integradas e política diária com solar'),('relatorio/revisar_anotacoes_visuais.py','Curva até100 km/h e diagnóstico da interrupção')]),
 ('Fechamento de montagem e chegada', [('relatorio/dimensionar_montagem.py','Retenção, ventilação e espaço de serviço'),('relatorio/fechar_viagem_chegada.py','Operação final e chegada a Chuí'),('relatorio/fechar_potencias_servicos.py','Potências e agenda dos serviços'),('src/motorhome/protecoes.py','Alocação por prioridade e triagem elétrica')]),
 ('Cabos — item 30',[(f'src/motorhome/{name}.py',name) for name in ['cabos_polares','cabo_hv']]+[('scripts/fechar_i30_corrente_maxima.py','Execução na corrente de pico')]),
 ('Cabine e climatização — itens 31 e 32',[(f'src/motorhome/{name}.py',name) for name in ['cabine','sistemas_termicos']]+[(f'scripts/{name}.py',name) for name in ['calcular_cabine','desenvolver_cabine_cfd','refinar_cabine_transiente','calcular_i32_protecao_parabrisa']]),
 ('Freios — item 33',[('src/motorhome/freios_axisimetricos.py','Modelo de condução r--z'),('scripts/integrar_freios_massa.py','Massa, forças e estudos de malha')]),
 ('Bateria, bomba e radiador — itens 34 e 35',[(f'src/motorhome/{name}.py',name) for name in ['bateria_carga','hidraulica','radiador_cruzado']]+[('scripts/calcular_bateria_carga.py','Execução das cargas'),('scripts/calcular_radiador_cruzado.py','Execução do radiador'),('relatorio/gerar_complementos_termicos.py','Campos e comparações térmicas')])]


def main():
    text=r'''
\clearpage\section{Códigos utilizados nas simulações}\label{anexo:codigos}
Este anexo atende à exigência do enunciado de incluir os códigos no próprio
relatório. Os núcleos numéricos e os dicionários CFD são apresentados integralmente.
Nos executores de apoio, \texttt{...} substitui trechos de importação,
configuração de gráficos, mensagens e exportação de arquivos; equações,
parâmetros, balanços e decisões de cálculo são preservados. Esses excertos
são para leitura, não arquivos autossuficientes de execução; sua numeração
de linhas é editorial. Cada entrada
informa o caminho e o início do SHA-256 do arquivo completo. Os originais
integrais, a configuração e os dados acompanham o pacote de fontes e
permanecem no repositório, sem depender da extração do PDF.

O cenário é \texttt{maxeon1560\_cfd\_modificado\_20261130}; as entradas
resolvidas estão em \path{entregas/integrado_maxeon1560_cfd_modificado/parametros_resolvidos.json}.
A cadeia de recálculo é executada com Python e \texttt{PYTHONPATH=src}.
O solver CFD é o OpenFOAM v2412: os dicionários definem sua configuração;
não se atribui ao grupo a autoria do código do solver. A auditoria de forças
executa somente pós-processamento dos campos salvos. Nos demais itens,
os módulos definem os balanços e os executores fixam contornos e estudos.

\begin{table}[htbp]\centering\small
\caption{Guia das listagens por resultado.}
\begin{tabularx}{\linewidth}{lX}\toprule
Item & Modelo e arquivos principais \\\midrule
19 & OpenFOAM: \texttt{controlDict}, \texttt{fvSchemes}, \texttt{fvSolution}; integração e médias \\
25--27 & \texttt{solar.py}, \texttt{reconciliacao.py}, \texttt{despacho\_diario.py}; política diária em \texttt{revisar\_calculos.py} \\
28--29 & envelope mecânico, \texttt{fechar\_i29\_velocidade.py}, replay geográfico \\
30 & \texttt{cabo\_hv.py}, \texttt{cabos\_polares.py}; corrente de fase e contornos \\
31--32 & rede da cabine, executores CFD e proteção solar \\
33 & \texttt{freios\_axisimetricos.py} e executor com massa/arrasto atuais \\
34--35 & bateria em carga, perdas hidráulicas, fluxo cruzado e executores \\
\bottomrule\end{tabularx}\end{table}
\input{listings_caracteres}
'''
    manifest=[]
    for group,entries in GROUPS:
        text+='\n\\FloatBarrier\\Needspace{8\\baselineskip}\\subsection{'+group+'}\n'
        for name,title in entries:
            path=ROOT/name
            digest=hashlib.sha256(path.read_bytes()).hexdigest()
            view=excerpt(ROOT,name)
            manifest.append(dict(path=name,sha256=digest,lines=len(path.read_text().splitlines()),**view))
            text+='\\subsubsection*{'+title.replace('_',r'\_')+'}\n'
            text+='\\noindent\\path{'+name+'}\\par\n'
            text+='\\noindent{\\footnotesize SHA-256 do arquivo completo: \\texttt{'+digest[:16]+'} (prefixo).}\\par\n'
            options='language=Python' if path.suffix=='.py' else 'language={}'
            if path.name=='gerar_complementos_termicos.py':
                options+=r',basicstyle={\ttfamily\fontsize{7}{8}\selectfont}'
            display=view.get('excerpt_path',name)
            if view['display_mode']=='excerpt':
                text+='\\noindent{\\footnotesize Excerto: trechos de apoio substituídos por \\texttt{...}.}\\par\n'
            text+='\\lstinputlisting['+options+']{../'+display+'}\n'
    (R/'anexo_codigos.tex').write_text(text)
    (R/'dados_revisao/indice_codigos_anexo.json').write_text(json.dumps(manifest,indent=2)+'\n')
    chars=sorted({c for row in manifest for c in (ROOT/row.get('excerpt_path',row['path'])).read_text() if ord(c)>127})
    special={'°':r'\ensuremath{^\circ}','±':r'\ensuremath{\pm}','²':r'\ensuremath{^2}','³':r'\ensuremath{^3}',
             '·':r'\ensuremath{\cdot}','¹':r'\ensuremath{^1}','×':r'\ensuremath{\times}',
             'Δ':r'\ensuremath{\Delta}','Σ':r'\ensuremath{\Sigma}','Ω':r'\ensuremath{\Omega}',
             '–':'--','—':'---','“':'"','”':'"','•':r'\ensuremath{\bullet}','…':'...',
             '′':"'",'⁴':r'\ensuremath{^4}','⁶':r'\ensuremath{^6}','⁻':r'\ensuremath{^-}',
             '←':r'\ensuremath{\leftarrow}','→':r'\ensuremath{\rightarrow}','∂':r'\ensuremath{\partial}',
             '∇':r'\ensuremath{\nabla}','−':'-','√':r'\ensuremath{\sqrt{}}','∞':r'\ensuremath{\infty}',
             '∫':r'\ensuremath{\int}','≈':r'\ensuremath{\approx}','≤':r'\ensuremath{\leq}','≥':r'\ensuremath{\geq}',
             '©':r'\copyright','½':r'\ensuremath{1/2}','ṁ':r'\ensuremath{\dot m}','̇':'.','º':r'\textsuperscript{o}'}
    for char,name in zip('αβγεηθμπρστω',['alpha','beta','gamma','epsilon','eta','theta','mu','pi','rho','sigma','tau','omega']):
        special[char]='\\ensuremath{\\'+name+'}'
    accents={'COMBINING ACUTE ACCENT':"'",'COMBINING GRAVE ACCENT':'`','COMBINING CIRCUMFLEX ACCENT':'^','COMBINING TILDE':'~','COMBINING CEDILLA':'c','COMBINING DIAERESIS':'"'}
    mappings=[]
    for char in chars:
        if char in special: replacement=special[char]
        else:
            decomposed=unicodedata.normalize('NFD',char)
            if len(decomposed)==2 and unicodedata.name(decomposed[1]) in accents:
                replacement='\\'+accents[unicodedata.name(decomposed[1])]+'{'+decomposed[0]+'}'
            else: raise ValueError('Caractere sem representação: '+repr(char))
        mappings.append('{'+char+'}{{'+replacement+'}}1')
    style=r'''\lstset{basicstyle=\ttfamily\fontsize{7}{8.3}\selectfont,
numbers=left,numberstyle=\tiny\color{gray},numbersep=5pt,
breaklines=true,breakatwhitespace=false,columns=fullflexible,keepspaces=true,
showstringspaces=false,tabsize=4,frame=single,framerule=0.2pt,
rulecolor=\color{gray!40},xleftmargin=1.5em,
keywordstyle=\color{blue!60!black},commentstyle=\color{green!35!black},
stringstyle=\color{orange!45!black},literate=
'''+ '\n'.join(mappings)+'}\n'
    (R/'listings_caracteres.tex').write_text(style)
    print(json.dumps(dict(files=len(manifest),source_lines=sum(row['lines'] for row in manifest),display_lines=sum(row['display_lines'] for row in manifest),excerpt_files=sum(row['display_mode']=='excerpt' for row in manifest))))


if __name__=='__main__':main()
