"""Consolida texto numérico e comparações na referência única do relatório."""
import copy
import hashlib
import json
import os
import sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/'src'),str(ROOT/'scripts')]
from referencia_atual import E, SCENARIO
from motorhome.reconciliacao import consumo_plano
import fechar_i29_velocidade as mission


def main():
    os.environ['MOTORHOME_SCENARIO']=SCENARIO
    c=json.loads((E/'parametros_resolvidos.json').read_text())
    p={k:v['value'] for k,v in c['parameters'].items()}
    aero=json.loads((ROOT/'relatorio/dados_revisao/cfd_preliminar_2026-11-30/auditoria.json').read_text())
    assert abs(p['cd_range'][1]-aero['cases'][1]['mean_cd_last500'])<1e-12
    assert p['area_m2']==aero['cases'][1]['area_ref_m2']
    mass=p['assembled_typical_mass_kg']
    road=lambda v:consumo_plano(v,mass,p['cd_range'][1],p['area_m2'],p['crr_range'][1],p['rho_range'][1],p['eta_traction_range'][1],aux_traction_kw=.7)
    r40,r80=road(40),road(80)
    values={'RefCd':(p['cd_range'][1],5),'RefArea':(p['area_m2'],5),'RefCdA':(p['area_m2']*p['cd_range'][1],4),
            'AeroQuarenta':(r40['aerodinamica_n'],0),'AeroOitenta':(r80['aerodinamica_n'],0),
            'TotalQuarenta':(r40['aerodinamica_n']+r40['rolamento_n'],0),
            'TotalOitenta':(r80['aerodinamica_n']+r80['rolamento_n'],0),
            'VCruzamento':(3.6*np.sqrt(2*r40['rolamento_n']/(p['rho_range'][1]*p['cd_range'][1]*p['area_m2'])),1),
            'RodasQuarenta':(r40['rodas_kw'],2),'RodasOitenta':(r80['rodas_kw'],2),
            'ConsCemQuarenta':(r40['kwh_km']*100,1),'ConsCemOitenta':(r80['kwh_km']*100,1)}
    envelope=json.loads((E/'dinamica_resistiva_sensibilidade/resumo.json').read_text())
    maximum=envelope['max_positive_wheel_demand']['positive_wheel_demand_kw']
    values['DemandaEnvelope']=(maximum,1)
    values['MotorEnvelope']=(maximum/.97,1)
    brakes=pd.read_csv(E/'freios_integrados/convergencia.csv')
    b=brakes[(abs(brakes.mass_kg-mass)<.001)&(brakes.regen_cap_hypothetical_kw==0)&(brakes.dt_s==.01)].iloc[0]
    values['FreioEnergiaMJ']=(b.friction_total_j/1e6,3)
    deck={}
    fmt=lambda v,n=1:f'{v:.{n}f}'.replace('.',',')
    rows=[]
    for a in aero['cases']:
        curves={v:consumo_plano(v,mass,a['mean_cd_last500'],a['area_ref_m2'],p['crr_range'][1],p['rho_range'][1],p['eta_traction_range'][1],aux_traction_kw=.7) for v in [40,80]}
        rows.append(' & '.join([a['label'],fmt(a['mean_cd_last500'],4),fmt(a['cda_m2'],3),
                    fmt(curves[40]['bateria_kw'],2),fmt(curves[80]['bateria_kw'],2),
                    fmt(curves[40]['kwh_km'],3),fmt(curves[80]['kwh_km'],3)])+r' \\')
        deck[a['label']]=curves
    table=r'''\begin{table}[htbp]\centering\small
\caption{Nova comparação com a mesma massa e área de referência: potências e consumos no lado da bateria. Sem painéis é comparação de resistência, sem atribuir a ele a geração do teto equipado.}\label{tab:deck}
\begin{tabular}{lrrrrrr}\toprule
Caso & $C_d$ & $C_dA$ [m²] & $P_{40}$ [kW] & $P_{80}$ [kW] & $e_{40}$ [kWh/km] & $e_{80}$ [kWh/km] \\\midrule
'''+ '\n'.join(rows)+r'\bottomrule\end{tabular}\end{table}'
    (ROOT/'relatorio/tabela_deck.tex').write_text(table+'\n')
    delta=aero['cases'][1]['cda_m2']-aero['cases'][0]['cda_m2']
    for speed,word in [(40,'Quarenta'),(80,'Oitenta')]:
        values['DeckKmEmpate'+word]=(5.94*.9/(.5*1.1*delta*(speed/3.6)**2/3600/.9),0)
    # Comparar geração convertida em HV com energia EXTRA retirada da bateria.
    summary=json.loads((E/'i29_fechamento/resumo.json').read_text())
    leader=next(r for r in summary['leaders_stage_b_1min'] if r['reserve_traction']==.1)
    conservative=next(r for r in summary['leaders_stage_b_1min'] if r['reserve_traction']==.2)
    mission._CTX.update(mission.preparar(1))
    v=leader['speed_kmh']; args=(leader['start_hour'],v,(.1,.2))
    replay=mission.avaliar(args,True)
    first=mission.primeira_reserva(replay,.1)
    first_solar=sum(r['traction_solar_kwh_interval'] for r in replay['trace'] if r['day']-1+r['hour_end']/24<=first['elapsed_days']+1e-9)
    comparison=json.loads((E/'i29_fechamento/comparacao_velocidades.json').read_text())
    comp=next(x for x in comparison if x['speed_kmh']==v)
    values.update({'MissaoV':(v,1),'MissaoDias':(leader['elapsed_days'],1),
        'MissaoVConservadora':(conservative['speed_kmh'],1),'MissaoDiasConservadora':(conservative['elapsed_days'],1),
        'MissaoRefinoDelta':(abs(leader['elapsed_days']-summary['leaders_stage_a_5min'][0]['elapsed_days']),3),
        'MissaoPrimeiraReservaDias':(first['elapsed_days'],2),'MissaoPrimeiraReservaKm':(first['distance_km'],0),
        'MissaoPrimeiraSolar':(first_solar,1),'MissaoBateriaSomenteKm':(88.2/leader['kwh_per_km'],0),
        'MissaoRegimeKm':(comp['km_dia_regime'],1),'MissaoRegimeHoras':(comp['h_dia_regime'],2),
        'MissaoQuarentaDias':(next(x['elapsed_days'] for x in comparison if x['speed_kmh']==40),1),
        'MissaoOitentaDias':(next(x['elapsed_days'] for x in comparison if x['speed_kmh']==80),1)})
    shaftloss=205000*(1/.95-1)
    def map_rate(speed):
        pm=road(speed)['rodas_kw']*1000/.97
        w=speed/3.6/.372*10; torque=pm/w
        losses=shaftloss*(.6*(torque/410)**2+.25*(w/500)**1.5+.1*w/500+.05)
        return ((pm+losses)/.98/1000+.7)/speed
    rate=map_rate(v)
    effective=road(v)['rodas_kw']/(rate*v-.7)
    previous=mission._CTX['params']['eta_traction_range'][1]
    mission._CTX['params']['eta_traction_range']=copy.copy(mission._CTX['params']['eta_traction_range'])
    mission._CTX['params']['eta_traction_range'][1]=effective
    mapped=mission.avaliar(args)
    mission._CTX['params']['eta_traction_range'][1]=previous
    values.update(MapaConsQuarenta=(map_rate(40),3),MapaConsOitenta=(map_rate(80),3),MapaMissaoDias=(mapped['elapsed_days'],1))
    standby=[]
    for watt,word in [(25,'VinteCinco'),(50,'Cinquenta')]:
        service=mission._CTX['service_day'];mission._CTX['service_day']=service+watt*24/1000
        r=mission.avaliar(args);mission._CTX['service_day']=service
        values['MissaoExtra'+word]=(r['elapsed_days'],1)
        standby.append(dict(extra_w=watt,elapsed_days=r['elapsed_days'],status=r['status']))
    tex='% Gerado por consolidar_referencia.py; cenário '+SCENARIO+'\n'
    tex+=''.join('\\newcommand{\\'+name+'}{'+fmt(val,n)+'}\n' for name,(val,n) in values.items())
    (ROOT/'relatorio/valores_referencia_unica.tex').write_text(tex)
    receipt=dict(scenario=SCENARIO,configuration_sha256=hashlib.sha256((ROOT/'config/parametros_globais.yaml').read_bytes()).hexdigest(),
                 p_reference={k:p[k] for k in ['assembled_typical_mass_kg','cd_range','area_m2','rho_range','crr_range','eta_traction_range']},
                 road_40=r40,road_80=r80,leader=leader,first_reserve=first,solar_before_first_reserve_kwh=first_solar,
                 motor_map_same_policy=mapped,standby_sensitivity=standby,
                 max_brake_mechanical_residual_j=float(brakes.mechanical_residual_j.abs().max()),
                 max_brake_thermal_residual_j=float(brakes.thermal_residual_j.abs().max()))
    (ROOT/'relatorio/dados_revisao/referencia_unica.json').write_text(json.dumps(receipt,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps(dict(values=values),ensure_ascii=False))


if __name__=='__main__': main()
