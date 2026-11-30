"""Apresenta a busca I29 e a rota já calculadas, sem simular outra arquitetura.

Gera mapa, curva de busca, macros e recibo das contas de interpretação.
"""
import hashlib
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'relatorio'
DATA = OUT/'dados_revisao'
sys.path.insert(0, str(ROOT/'src'))
from motorhome.reconciliacao import consumo_plano


def main():
    folder=ROOT/'entregas/integrado_maxeon1560_cfd_modificado/i29_fechamento'
    summary=json.loads((folder/'resumo.json').read_text())
    leader=next(r for r in summary['leaders_stage_b_1min'] if r['reserve_traction']==.1)
    for name, expected in [('etapa_a_5min.json',2784),('etapa_b_1min.json',294)]:
        rows=json.loads((folder/name).read_text())
        assert len(rows)==expected
        feasible=[r for r in rows if r['reserve_traction']==.1 and r['status']=='chegada_condicional']
        if name.startswith('etapa_b'):
            assert abs(min(r['elapsed_days'] for r in feasible)-leader['elapsed_days'])<1e-10
        if name.startswith('etapa_a'):coarse=feasible
        else:fine=feasible
    params=json.loads((ROOT/'entregas/integrado_maxeon1560_cfd_modificado/parametros_resolvidos.json').read_text())['parameters']
    p={k:v['value'] for k,v in params.items()}
    v=leader['speed_kmh'];days=leader['elapsed_days'];tot=leader['totals']
    c=consumo_plano(v,p['assembled_typical_mass_kg'],p['cd_range'][1],p['area_m2'],
                   p['crr_range'][1],p['rho_range'][1],p['eta_traction_range'][1],
                   aux_traction_kw=p['traction_aux_assumed_w']/1000)
    battery_kw=leader['kwh_per_km']*v
    wheels_kw=(battery_kw-.7)*.9
    initial=112.4
    final=98*leader['soc_final_traction']+14.4*leader['soc_final_service']
    residual=initial+tot['pv_kwh']-final-tot['traction_used_kwh']-tot['service_used_kwh']-tot['loss_kwh']-tot['curtailed_kwh']
    assert abs(c['kwh_km']-leader['kwh_per_km'])<1e-10
    assert abs(residual)<1e-6
    assert abs(tot['driving_h']-7000/v)<1e-6
    analytic=3.6*(700*.9/(1.1*p['cd_range'][1]*p['area_m2']))**(1/3)
    result=dict(speed_kmh=v,elapsed_days=days,driving_h=tot['driving_h'],
                parked_h=24*days-tot['driving_h'],mean_driving_h_day=tot['driving_h']/days,
                mean_km_day=7000/days,battery_kw=battery_kw,motor_shaft_kw=wheels_kw/.97,
                analytical_minimum_kwh_km_speed=analytic,final_stored_kwh=final,
                global_energy_residual_kwh=residual,totals=tot,
                numerical_scope=summary['method'],global_optimum_claimed=False)
    values={'MissaoMotor':wheels_kw/.97,'MissaoBat':battery_kw,'MissaoVolante':tot['driving_h'],
            'MissaoMediaVolante':tot['driving_h']/days,'MissaoEspera':(24*days-tot['driving_h'])/24,
            'MissaoMediaKm':7000/days,'MissaoVanalitica':analytic,'MissaoPV':tot['pv_kwh'],
            'MissaoSolarTracao':tot['traction_solar_kwh'],'MissaoSolarServicos':tot['service_solar_kwh'],
            'MissaoUsoTracao':tot['traction_used_kwh'],'MissaoUsoServicos':tot['service_used_kwh'],
            'MissaoPerdas':tot['loss_kwh'],'MissaoCortes':tot['curtailed_kwh'],'MissaoEnergiaFinal':final}
    fmt=lambda x,n=2:f'{x:.{n}f}'.replace('.',',')
    (OUT/'valores_missao_explicados.tex').write_text('% Gerado por explicar_missao.py\n'+
        '\n'.join('\\newcommand{\\'+k+'}{'+fmt(v)+'}' for k,v in values.items())+'\n')
    fig,ax=plt.subplots(figsize=(8.2,3.1),layout='constrained')
    for rows,label,mark in [(coarse,'Etapa A: grade ampla','o'),(fine,'Etapa B: refino local','.')]:
        frame=pd.DataFrame(rows)
        frame=frame.loc[np.isclose(frame.start_hour,18)].sort_values('speed_kmh')
        ax.plot(frame.speed_kmh,frame.elapsed_days,marker=mark,ms=4,lw=1,label=label)
    ax.scatter([v],[days],color='crimson',zorder=5,label=f'Melhor combinação: {v} km/h')
    ax.set(xlabel='Velocidade durante o movimento [km/h]',ylabel='Tempo total até 7000 km [dias]',
           title='Dia prescrito repetido; janela 18–02h; reservas 10/20%')
    ax.grid(alpha=.25);ax.legend(fontsize=8)
    fig.savefig(OUT/'figuras/i29_busca_velocidade.png',dpi=180);plt.close(fig)
    route=pd.read_csv(DATA/'rota_fontes/relevo.csv')
    meta=json.loads((DATA/'rota_fontes/resumo_rota_real.json').read_text())
    waypoints=meta['configuration']['waypoints']
    fig,ax=plt.subplots(figsize=(5.8,6),layout='constrained')
    ax.plot(route.longitude_deg,route.latitude_deg,color='#2365a0',lw=1.5,label='Rota rodoviária amostrada')
    selected=['Belém','São Luís','Fortaleza','Natal','Salvador','Vitória','Rio de Janeiro','Santos','Florianópolis','Porto Alegre','Chuí']
    for i,w in enumerate(waypoints):
        if w['name'] not in selected:continue
        ax.scatter(w['lon'],w['lat'],s=13,color='#2365a0')
        off=(-6,6) if w['name'] in ['Belém','Porto Alegre','Chuí','Santos'] else (6,-9)
        if w['name']=='São Luís':off=(5,-14)
        ax.annotate(w['name'],(w['lon'],w['lat']),xytext=off,textcoords='offset points',fontsize=8,
                    ha='right' if off[0]<0 else 'left')
    lon=np.interp(7000,route.distance_km,route.longitude_deg)
    lat=np.interp(7000,route.distance_km,route.latitude_deg)
    ax.scatter(lon,lat,marker='*',s=80,color='#d85a12',zorder=6)
    ax.annotate('Marco de 7000 km',(lon,lat),xytext=(25,-19),textcoords='offset points',fontsize=8,
                arrowprops=dict(arrowstyle='-',color='#d85a12'),color='#b2440a')
    ax.set(xlabel='Longitude [°]',ylabel='Latitude [°]',title='Belém–Chuí: 7511,3 km no traçado adotado',xlim=(-57,-30))
    ax.set_aspect(1/np.cos(np.radians(18)));ax.grid(alpha=.25)
    fig.savefig(OUT/'figuras/rota_belem_chui.png',dpi=180);plt.close(fig)
    result['milestone_7000_coordinates']={'lat':lat,'lon':lon}
    result['source_hashes']={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
        for p in [folder/'resumo.json',folder/'etapa_a_5min.json',folder/'etapa_b_1min.json',
                  DATA/'rota_fontes/relevo.csv']}
    (DATA/'memorial_missao.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps(result,ensure_ascii=False))


if __name__=='__main__':main()
