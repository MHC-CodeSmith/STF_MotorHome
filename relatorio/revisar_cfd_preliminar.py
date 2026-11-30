"""Audita históricos recebidos da frente CFD; não executa solver nem muda a energia.

Reprodução: python relatorio/revisar_cfd_preliminar.py
Os arquivos originais e dicionários das duas etapas ficam em dados_revisao/.
"""
import csv
import hashlib
import json
import re
import statistics
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'dados_revisao/cfd_preliminar_2026-11-30'


def main():
    status = json.loads((DATA / 'steady_status.json').read_text())
    results = []
    fig, ax = plt.subplots(figsize=(8.6, 3.3))
    for case, label in [('02_modificado_a_sem_paineis', 'Sem painéis'),
                        ('02_modificado_b_com_paineis', 'Com painéis')]:
        with (DATA / f'{case}_steady_history.csv').open() as stream:
            rows = list(csv.DictReader(stream))
        vals = [float(r['Cd']) for r in rows if r['stage'] == 'high_order']
        assert len(vals) == 650
        assert sum(r['stage'] == 'upwind_stabilisation' for r in rows) == 150
        stage = status['jobs'][case]['stages'][-1]
        assert stage['stage'] == 'high_order' and not stage['accepted']
        mean = statistics.mean(vals[-500:])
        amplitude = (max(vals[-50:])-min(vals[-50:]))/statistics.mean(vals[-50:])
        assert abs(mean-stage['mean_cd_last500']) < 1e-12
        assert abs(amplitude-stage['cd_range_last50_relative']) < 1e-12
        raw = [line.split() for line in (DATA/case/'coefficient_high_order.dat').read_text().splitlines()
               if line.strip() and not line.startswith('#')]
        assert len(raw) == len(vals)
        assert max(abs(float(row[1])-v) for row, v in zip(raw, vals)) < 5.1e-9
        log = (DATA/case/'ultima_iteracao_log.txt').read_text()
        assert '\nEnd\n' in log
        for field in ['p', 'Ux', 'Uy', 'Uz', 'k', 'omega']:
            first = float(re.search('Solving for '+field+r', Initial residual = ([\deE.+-]+)', log)[1])
            assert abs(first-stage['last_initial_residuals'][field]) < 1e-12
        control = (DATA / case / 'high_order/controlDict').read_text()
        param = lambda key: float(re.search(r'\b'+key+r'\s+([\d.eE+-]+)', control)[1])
        area, speed, rho = [param(k) for k in ['Aref', 'magUInf', 'rhoInf']]
        cda = mean*area
        result = dict(case=case, label=label, mean_cd_last500=mean,
                      range_over_mean_last50=amplitude, area_ref_m2=area,
                      speed_ms=speed, rho_kgm3=rho, cda_m2=cda,
                      force_n=.5*rho*cda*speed**2,
                      power_kw=.5*rho*cda*speed**3/1000,
                      residuals=stage['last_initial_residuals'],
                      accepted=False)
        results.append(result)
        ax.plot(range(1, 651), vals, label=f'{label}: média {mean:.4f}', lw=1.2)
    assert results[0]['area_ref_m2'] == results[1]['area_ref_m2']
    ax.axvspan(151, 650, alpha=.09, color='gray', label='Últimas 500 iterações')
    ax.set(xlabel='Iterações da etapa linearUpwind (não é tempo físico)',
           ylabel='$C_d$', title='Carroceria modificada — resultados preliminares não convergidos')
    ax.grid(alpha=.25)
    ax.legend(fontsize=8, loc='best')
    fig.tight_layout()
    fig.savefig(ROOT/'figuras/cfd_preliminar_iteracoes.png', dpi=190)
    plt.close(fig)
    receipt = dict(date='2026-11-30', source_lane='Aceleração CFD no Hipólito',
                   source_session='cd3935d2b3d0495f8cfb801cdf9b6491',
                   method='iterative averages; not physical-time averages',
                   physical_validation=False, mesh_independence=False,
                   energy_configuration_changed=True, cases=results,
                   panel_relative_increase=results[1]['cda_m2']/results[0]['cda_m2']-1,
                   hashes={str(p.relative_to(DATA)):hashlib.sha256(p.read_bytes()).hexdigest()
                           for p in sorted(DATA.rglob('*'))
                           if p.is_file() and p.name != 'auditoria.json'})
    (DATA/'auditoria.json').write_text(json.dumps(receipt, indent=2)+'\n')
    fmt = lambda x, n=4: f'{x:.{n}f}'.replace('.', ',')
    lines = [r'\begin{table}[htbp]\centering\small',
             r'\caption{Nova comparação da carroceria modificada: médias das últimas 500 iterações, não convergidas. Amplitude nas últimas 50; residual inicial do primeiro corretor de pressão da última iteração.}',
             r'\label{tab:cfdpreliminar}',
             r'\begin{tabular}{lrrrr}\toprule',
             r'Configuração & $\overline{C_d}$ & $C_dA$ (m²) & Amplitude/média & Residual $p$ \\\midrule']
    for r in results:
        lines.append(f"{r['label']} & {fmt(r['mean_cd_last500'])} & {fmt(r['cda_m2'])} & "
                     f"{fmt(100*r['range_over_mean_last50'],2)}\\% & {fmt(r['residuals']['p'],6)} \\")
        lines[-1] += '\\'
    lines += [r'\bottomrule\end{tabular}', r'\end{table}']
    (ROOT/'tabela_cfd_preliminar.tex').write_text('\n'.join(lines)+'\n')
    print(json.dumps({'cases': results, 'panel_relative_increase':receipt['panel_relative_increase']}))


if __name__ == '__main__':
    main()
