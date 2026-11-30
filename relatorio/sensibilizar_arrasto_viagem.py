"""Isola CdA em I29; não altera CAD, CFD, FV ou configuração canônica.

As reduções adicionais são metas de sensibilidade, não resultados CFD.
Busca local de velocidades com partida18h; não demonstra ótimo global.
"""
import copy
import os
import hashlib
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import fechar_i29_velocidade as mission


def initialize():
    os.environ["MOTORHOME_SCENARIO"]="maxeon1560_cfd_modificado_20261130"
    mission._CTX.update(mission.preparar(1))


def evaluate(job):
    name,cda,speed=job
    p=mission._CTX['params']
    p['cd_range']=copy.copy(p['cd_range'])
    p['cd_range'][1]=cda/p['area_m2']
    row=mission.avaliar((18.,speed,(.1,.2)))
    row.update(sensitivity=name,cda_m2=cda)
    assert row['status']=='chegada_condicional'
    assert abs(row['energy_residual_kwh'])<1e-6
    assert row['external_electric_energy_kwh']==0
    return row


def main():
    folder=ROOT/'relatorio/dados_revisao'
    aero=json.loads((folder/'cfd_preliminar_2026-11-30/auditoria.json').read_text())
    new=aero['cases'][1]['cda_m2']
    base=json.loads((ROOT/'entregas/integrado_maxeon1560/parametros_resolvidos.json').read_text())
    p={k:v['value'] for k,v in base['parameters'].items()}
    historical=p['cd_range'][1]*p['area_m2']
    scenarios=[('nova_CFD_preliminar',new),('meta_menos10pct',new*.9),('meta_menos20pct',new*.8)]
    jobs=[]
    for name,cda in scenarios:
        analytic=3.6*(700*.9/(1.1*cda))**(1/3)
        center=round(analytic,1)
        speeds=sorted(set([20.5,40.,80.]+[round(center+i*.1,1) for i in range(-10,11)]))
        jobs.extend((name,cda,speed) for speed in speeds)
    with ProcessPoolExecutor(max_workers=2,initializer=initialize) as pool:
        rows=list(pool.map(evaluate,jobs,chunksize=2))
    old=json.loads((ROOT/'entregas/integrado_maxeon1560/i29_fechamento/comparacao_velocidades.json').read_text())
    ref=json.loads((ROOT/'entregas/integrado_maxeon1560/i29_fechamento/resumo.json').read_text())
    reference=next(x for x in ref['leaders_stage_b_1min'] if x['reserve_traction']==.1)
    summaries=[dict(name='referencia_historica',cda_m2=historical,
                    best_speed_kmh=20.5,best_days=reference['elapsed_days'],
                    days_fixed_20_5=reference['elapsed_days'],
                    days_fixed_40=next(x['elapsed_days'] for x in old if x['speed_kmh']==40),
                    days_fixed_80=next(x['elapsed_days'] for x in old if x['speed_kmh']==80))]
    for name,cda in scenarios:
        group=[x for x in rows if x['sensitivity']==name]
        local=[x for x in group if x['speed_kmh'] not in [40,80]]
        best=min(local,key=lambda x:(x['elapsed_days'],x['speed_kmh']))
        assert best['speed_kmh'] not in [min(x['speed_kmh'] for x in local if x['speed_kmh']!=20.5),max(x['speed_kmh'] for x in local)]
        case=lambda speed:next(x['elapsed_days'] for x in group if x['speed_kmh']==speed)
        summaries.append(dict(name=name,cda_m2=cda,best_speed_kmh=best['speed_kmh'],best_days=best['elapsed_days'],
                              days_fixed_20_5=case(20.5),days_fixed_40=case(40),days_fixed_80=case(80)))
    speed=20.5/3.6
    drag=.5*1.1*historical*speed**2
    rolling=p['assembled_typical_mass_kg']*.012*9.81
    receipt=dict(method='one-minute chronological replay; fixed18–02h; local speed grid near analytic minimum; no global optimum',
                 reference_cda_m2=historical,new_cfd_not_converged=True,
                 additional_reductions_are_targets_not_cfd=True,solar_and_masses_preserved=True,
                 no_new_geometry_or_cfd=True,cases=rows,summary=summaries,
                 at_20_5_kmh=dict(aero_force_n=drag,rolling_force_n=rolling,
                                   drag_fraction_resistive_force=drag/(drag+rolling)),
                 max_energy_residual_kwh=max(abs(x['energy_residual_kwh']) for x in rows),
                 yaml_sha256=hashlib.sha256((ROOT/'config/parametros_globais.yaml').read_bytes()).hexdigest())
    (folder/'sensibilidade_arrasto_viagem.json').write_text(json.dumps(receipt,indent=2,ensure_ascii=False)+'\n')
    labels={'referencia_historica':'Base histórica','nova_CFD_preliminar':'Nova CFD (preliminar)',
            'meta_menos10pct':'Meta: nova CFD menos 10\\%','meta_menos20pct':'Meta: nova CFD menos 20\\%'}
    fmt=lambda x,n=1:f'{x:.{n}f}'.replace('.',',')
    table=[r'\begin{table}[htbp]\centering\small',
           r'\caption{Sensibilidade isolada de arrasto na viagem de 7000 km. Mesmos bancos, FV, serviços, reservas e janela18--02h; a nova CFD equipada é a referência nominal; metas são reduções hipotéticas.}',
           r'\label{tab:arrasto7000}',r'\begin{tabular}{lrrrrr}\toprule',
           r'Cenário & $C_dA$ [m²] & $v$ [km/h] & Prazo [dias] & 40 km/h [dias] & 80 km/h [dias] \\\midrule']
    for x in summaries:
        table.append(' & '.join([labels[x['name']],fmt(x['cda_m2'],3),fmt(x['best_speed_kmh']),fmt(x['best_days']),fmt(x['days_fixed_40']),fmt(x['days_fixed_80'])])+r' \\')
    table.extend([r'\bottomrule\end{tabular}\end{table}'])
    (ROOT/'relatorio/tabela_sensibilidade_arrasto.tex').write_text('\n'.join(table)+'\n')
    vals={'ArrastoNovoPrazo':summaries[1]['best_days'],'ArrastoNovoV':summaries[1]['best_speed_kmh'],
          'ArrastoMetaVintePrazo':summaries[-1]['best_days'],'ArrastoMetaVinteV':summaries[-1]['best_speed_kmh'],
          'ArrastoNovoGanhoDias':summaries[0]['best_days']-summaries[1]['best_days'],
          'ArrastoNovoReducao':100*(1-new/historical)}
    (ROOT/'relatorio/valores_arrasto_missao.tex').write_text('% Gerado por sensibilizar_arrasto_viagem.py\n'+
        '\n'.join('\\newcommand{\\'+k+'}{'+fmt(v)+'}' for k,v in vals.items())+'\n')
    print(json.dumps({'summary':summaries,'at_20_5_kmh':receipt['at_20_5_kmh'],'max_energy_residual_kwh':receipt['max_energy_residual_kwh']},ensure_ascii=False),flush=True)


if __name__=='__main__':main()
