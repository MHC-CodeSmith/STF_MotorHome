"""Close the user-authorized eight-hour CFD budget and publish honest local diagnostics."""
import json
import os
import re
import subprocess
import time
from pathlib import Path

REPO=Path(__file__).resolve().parents[1]
OUT=REPO/'entregas/comparacao_carrocerias_2026-11-27/prazo_8h_2026-11-29'
CACHE=Path('/home/hipolito/stf-aero-cache')
ENV=os.environ.copy();ENV['XDG_RUNTIME_DIR']='/run/user/1000'
UNITS=['stf-aero-steady-deadline-20261129','stf-aero-deadline-8h-v2-20261129','stf-aero-deadline-8h-20261129','stf-aero-physical-time-20261129','stf-aero-modified-recovery-20261129']

def main():
    # End only this project's budgeted computations. All logs/checkpoints are retained.
    for unit in UNITS:
        subprocess.run(['systemctl','--user','stop',unit],env=ENV,check=False)
    time.sleep(3)
    state=json.loads((OUT/'status.json').read_text())
    steady_path=OUT/'steady_status.json'
    if steady_path.exists():
        steady=json.loads(steady_path.read_text())
        from cfd_estacionario_prazo import collect
        for name,job in steady.get('jobs',{}).items():
            case=CACHE/'steady_simplec_deadline_20261129'/name
            label=job.get('stage')
            if label and (case/('log.'+label)).exists():
                job['at_budget_close']=collect(case,label)
        state['steady_fallback']=steady

    state['budget_closed_unix']=time.time()
    state['budget_closed_by']='automatic local completion publisher or independent 8-hour deadline timer'
    (OUT/'final_status.json').write_text(json.dumps(state,indent=2)+'\n')
    lines=['# CFD — fechamento do prazo de oito horas','',
        'O orçamento de execução foi encerrado. Logs e checkpoints foram preservados.',
        'Nenhum Cd foi ajustado para corresponder a um valor esperado.',
        'Concordância curta e saída normal do solver não comprovam validação física, independência de malha ou independência temporal.','',
        f"Estado final do executor: {state.get('status')}; maxCo selecionado: {state.get('chosen_maxCo')}",'',
        '| Caso | Tempo físico (s) | Cd instantâneo | Média física após 0,54 s | Janela completa | Estabilidade de blocos <1% |',
        '|---|---:|---:|---:|---|---|']
    for row in state.get('live',[]):
        lines.append(f"| {row['case']} | {row['physical_time_s']:.6f} | {row['Cd_last']:.8f} | {row['Cd_time_weighted_after_0_54s']} | {row['statistical_window_complete']} | {row['mean_stability_screen_passed']} |")
    if 'steady_fallback' in state:
        steady=state['steady_fallback']
        lines.extend(['','## Alternativa estacionária SIMPLEC','', 'Estado: '+steady['status'],''])
        for name,job in steady.get('jobs',{}).items():
            row=job.get('at_budget_close',{})
            lines.append(f"{name}: etapa {row.get('stage')}; Cd médio de iterações {row.get('mean_cd_last500')}; aceitação estrita {row.get('accepted',False)}. Não é média física.")
    lines.extend(['','Sem janela completa, não apresentar a média como estatística final.',
        'Resultados estacionários anteriores: Cd 0,404092 sem painéis e 0,467336 com painéis; não convergidos.',
        'Método, comparações e entradas: status.json/final_status.json, protocolos no cache e docs/AUDITORIA_CFD_AULA_E_PRAZO_8H.md.',''])
    (OUT/'FECHAMENTO.md').write_text('\n'.join(lines))
    try:
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        from matplotlib.backends.backend_pdf import PdfPages
        import csv
        with PdfPages(OUT/'fechamento_cfd_8h.pdf') as pdf:
            fig=plt.figure(figsize=(8.27,11.69));ax=fig.add_subplot(111);ax.axis('off')
            ax.text(0,1,'CFD — encerramento do prazo de 8 horas',va='top',fontsize=15)
            body=['Estado: '+str(state.get('status')),
                  'Modelo modificado; com e sem painéis; OpenFOAM v2412.',
                  'Não há validação física nem independência de malha demonstradas.','']
            for r in state.get('live',[]):
                body.extend([r['case'],f"Tempo físico: {r['physical_time_s']:.6f} s; Cd instantâneo: {r['Cd_last']:.6f}",
                    f"Cd médio após 0,54 s: {r['Cd_time_weighted_after_0_54s']}",
                    f"Janela completa: {r['statistical_window_complete']}; blocos estáveis: {r['mean_stability_screen_passed']}",''])
            if 'steady_fallback' in state:
                for name,job in state['steady_fallback'].get('jobs',{}).items():
                    r=job.get('at_budget_close',{})
                    body.extend([name+' (SIMPLEC)',f"Etapa: {r.get('stage')}; Cd médio iterativo: {r.get('mean_cd_last500')}",
                                 f"Aceitação estrita: {r.get('accepted',False)}",''])
            body.extend(['Médias estacionárias anteriores (não convergidas):',
                         'Sem painéis: Cd 0,404092; com painéis: Cd 0,467336.',
                         'Resultados, hipóteses e limitações completos em FECHAMENTO.md.'])
            ax.text(0,.93,'\n'.join(body),va='top',fontsize=10);pdf.savefig(fig);plt.close(fig)
            fig,ax=plt.subplots(figsize=(9,5))
            for path in sorted(p for p in OUT.glob('*_history.csv') if not p.name.endswith('_steady_history.csv')):
                with path.open() as f: data=list(csv.DictReader(f))
                ax.plot([float(r['physical_time_s']) for r in data],[float(r['Cd']) for r in data],label=path.name.split('_history')[0])
            ax.axvline(.54,color='gray',ls='--',label='Início da janela de média')
            ax.set(xlabel='Tempo físico (s)',ylabel='Cd',title='Histórico físico — conferir janela antes de interpretar médias')
            ax.legend(fontsize=7);ax.grid(alpha=.25);fig.tight_layout();pdf.savefig(fig);plt.close(fig)
            if list(OUT.glob('*_steady_history.csv')):
                fig,ax=plt.subplots(figsize=(9,5))
                for path in sorted(OUT.glob('*_steady_history.csv')):
                    with path.open() as f: data=list(csv.DictReader(f))
                    for stage in ['upwind_stabilisation','high_order']:
                        selected=[r for r in data if r['stage']==stage]
                        if selected:ax.plot([float(r['iteration']) for r in selected],[float(r['Cd']) for r in selected],
                            label=path.name.split('_steady_history')[0]+' '+stage,ls='--' if stage=='upwind_stabilisation' else '-')
                ax.set(xlabel='Iteração estacionária (não é tempo físico)',ylabel='Cd',title='SIMPLEC: estabilização e verificação com esquema original')
                ax.legend(fontsize=6);ax.grid(alpha=.25);fig.tight_layout();pdf.savefig(fig);plt.close(fig)
    except ImportError:
        (OUT/'pdf_indisponivel.txt').write_text('Matplotlib indisponível; fechamento completo em Markdown/JSON.\n')

if __name__=='__main__':main()
