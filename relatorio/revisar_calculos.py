"""Correções rastreáveis do memorial, sem alterar o YAML ou saídas históricas.

Executar da raiz: python relatorio/revisar_calculos.py. Usa apenas as entradas
resolvidas arquivadas do cenário maxeon1560_independente. Não roda CFD nem CAD.
"""
import ast
import csv
import hashlib
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import yaml
from scipy.integrate import quad

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/'src'), str(ROOT/'scripts'), str(ROOT/'relatorio')]
from fechar_i30_corrente_maxima import _cabo_de_bitola, _corrente_fase
from motorhome.cabo_hv import CondicoesContorno, resolver_estacionario
from motorhome.reconciliacao import consumo_plano
import analisar_geracao_portateis_p5 as solar_study
import gerar_figuras
import gerar_complementos_termicos

from referencia_atual import E
OUT = ROOT/'relatorio/dados_revisao'


def config():
    return json.loads((E/'parametros_resolvidos.json').read_text())


def inventory():
    """Aplica aos momentos as mesmas translações da montagem detalhada vigente.

    Não muda massa nem duplica offsets nos envelopes usados pela renderização.
    x do inventário aponta para trás; x da renderização aponta para a frente.
    """
    rows=list(csv.DictReader((E/'integracao/inventario_massas.csv').open()))
    changes=[]
    cfg=config()
    offsets_done=cfg.get('_execution',{}).get('scenario') in cfg['development'].get('final_inventory_offsets',{}).get('scenarios',[])
    for row in rows:
        point=np.array(ast.literal_eval(row['cg_m']), dtype=float)
        delta=np.zeros(3)
        name, layout=row['id'],row['layout']
        if 'US5000' in name:
            delta=np.array([-.006,0,.320]) if layout=='A_fixa' else np.array([0,-.185,0])
        if name=='cooktop_armazenado': delta[0]=.060
        if layout!='A_fixa' and name in ['tanque_limpa','agua_limpa']: delta[1]=-.045
        if layout!='A_fixa' and name=='divisoria_2.54': delta[0]=-.112
        if offsets_done: delta=np.zeros(3)
        if layout=='A_fixa' and name=='inversor': delta[2]-=.025
        if np.any(delta):
            changes.append({'layout':layout,'id':name,'mass_kg':float(row['mass_kg']),
                            'old_cg_m':point.tolist(),'delta_inventory_m':delta.tolist()})
        row['cg_m']=(point+delta).tolist()
        row['mass_kg']=float(row['mass_kg'])
    pd.DataFrame(rows).to_csv(OUT/'inventario_coordenadas_montagem.csv',index=False)
    nom=json.loads((E/'integracao/layouts_massas.json').read_text())['layouts']
    historical=json.loads((ROOT/'entregas/integrado_maxeon1560/integracao/layouts_massas.json').read_text())['layouts']
    results={}
    for layout, previous in nom.items():
        subset=[r for r in rows if r['layout']==layout]
        m=sum(r['mass_kg'] for r in subset)
        cg=sum((r['mass_kg']*np.array(r['cg_m']) for r in subset),start=np.zeros(3))/m
        rear=m*cg[0]/4.035
        results[layout]={'mass_kg':m,'cg_m':cg.tolist(),'front_kg':m-rear,'rear_kg':rear,
                         'old_cg_m':[historical[layout]['nominal'][k] for k in ['cg_x_m','cg_y_m','cg_z_m']],
                         'old_cg_source':'entregas/integrado_maxeon1560/integracao/layouts_massas.json',
                         'resolved_inventory_offsets_applied':offsets_done}
        assert abs(m-previous['nominal']['mass_kg'])<1e-6
    # Aceleração recalculada com os momentos finais; mesmo envelope de potência.
    c=config(); p={k:v['value'] for k,v in c['parameters'].items()}
    a=c['development']['performance_envelope']; n=results['A_fixa'];m=n['mass_kg'];x,_,h=n['cg_m']
    acc=[]
    for r in [.372,2.255/(2*np.pi)]:
        def acceleration(v):
            resistance=.5*p['rho_range'][1]*p['cd_range'][1]*p['area_m2']*v*v+p['crr_range'][1]*m*9.80665
            drive=min(a['peak_torque_nm']*10*.97/r,a['peak_motor_w']*.97/max(v,.001))
            adhesion=(.8*9.80665*(4.035-x)/4.035-resistance/m)/(1+.8*h/4.035)
            return min((drive-resistance)/m,adhesion)
        for v in [90,100]:
            t,err=quad(lambda v:1/acceleration(v),0,v/3.6,epsabs=1e-7,
                       points=[a['peak_motor_w']*r/(a['peak_torque_nm']*10)])
            acc.append({'radius_m':r,'target_kmh':v,'time_s':t,'quadrature_error_s':err})
    return {'translations':changes,'layouts':results,'acceleration':acc}


def daily_solar(c):
    """I27: política construtiva diária, sem alegar ótimo global.

    00--06h e 17h30--24h para dirigir; portáteis 06h30--17h.
    Energia de tração limitada a SOC >=30%, carga somente parado. Serviços
    mantidos separados, inicialmente cheios, mesma média diária da referência.
    """
    p,base=solar_study.base_solar(c)
    step=5;dt=step/60
    _,roof=solar_study.serie(base,p['roof_power_48v_study_wp'],p['pv_gamma'],0,0,step)
    _,port=solar_study.serie(base,p['portable_wp'],p['portable_gamma'],45,0,step)
    mean=sum(l['energy_ac_or_dc_kwh_day']['base']/(p['eta_inverter'] if l['side']=='AC' else p['eta_lv']) for l in c['loads'])+p['inverter_idle_w']*24/1000
    cases=[]
    for speed in sorted(set([20.7,38.4,40]+[round(x,1) for x in np.arange(20,50.01,.1)])):
        T,S=98.,14.4;d=hv=loss=curtail=used=0.;hours=0.;history=[]
        e=consumo_plano(speed,p['assembled_typical_mass_kg'],p['cd_range'][1],p['area_m2'],
                       p['crr_range'][1],p['rho_range'][1],p['eta_traction_range'][1],
                       aux_traction_kw=p['traction_aux_assumed_w']/1000)
        for k in range(len(roof)):
            hour=(k+.5)*dt;planned=hour<6 or hour>=17.5
            distance=min(speed*dt,max(0,T-29.4)/e['kwh_km']) if planned else 0.
            pv=(roof[k]+(port[k] if 6.5<=hour<17 else 0))*dt
            need=mean*dt/24;serv=min(pv,max(0,14.4-S+need)/.95)
            S+=serv*.95-need
            extra=pv-serv
            incoming=extra*.9 if not distance and extra*.9/dt>=.38 else 0.
            accepted=min(incoming,98-T)
            hv+=accepted;curtail+=extra-incoming+incoming-accepted
            T+=accepted-distance*e['kwh_km'];d+=distance;hours+=distance/speed
            history.append({'hour':(k+1)*dt,'distance_km':d,'soc_t':T/98,'soc_s':S/14.4})
        assert T>=29.4-1e-9 and S>=2.88-1e-9 and hours<=12.5+1e-8
        assert abs(98+hv-T-d*e['kwh_km'])<1e-8
        if speed in [20.7,38.4,40]:
            pd.DataFrame(history).to_csv(OUT/f'i27_solar_{speed}.csv',index=False)
        cases.append({'speed_kmh':speed,'distance_km':d,'driving_h':hours,'traction_solar_kwh':hv,
                      'soc_traction_final':T/98,'soc_service_final':S/14.4,'motor_power_kw':e['rodas_kw']/.97})
    return {'cases_reference':[r for r in cases if r['speed_kmh'] in [20.7,38.4,40]],
            'best_on_20_to_50_grid_01kmh':max(cases,key=lambda r:r['distance_km']),
            'scope':'best constant speed of fixed two-window policy, not a global optimum'}


def write_values(inv,daily=None):
    n=inv['layouts']['A_fixa'];a=inv['acceleration']
    def fmt(v,d):return f'{v:.{d}f}'.replace('.',',')
    values={'CgX':fmt(n['cg_m'][0],3),'CgY':fmt(n['cg_m'][1],3),'CgZ':fmt(n['cg_m'][2],3),
            'EixoDianteiro':fmt(n['front_kg'],0),'EixoTraseiro':fmt(n['rear_kg'],0),
            'AcelNoventa':fmt(a[0]['time_s'],1),'AcelCem':fmt(a[1]['time_s'],1),
            'AcelRaioNoventa':fmt(a[2]['time_s'],2),'AcelRaioCem':fmt(a[3]['time_s'],2)}
    text='% Gerado por revisar_calculos.py; correções de momentos, sem alterar massa.\n'
    text+='\n'.join('\\renewcommand{\\'+k+'}{'+v+'}' for k,v in values.items())+'\n'
    if daily is not None:
        b=daily['best_on_20_to_50_grid_01kmh']
        extra={'DiaSolarVel':fmt(b['speed_kmh'],1),'DiaSolarKm':fmt(b['distance_km'],1),
               'DiaSolarHoras':fmt(b['driving_h'],2),'DiaSolarMotor':fmt(b['motor_power_kw'],2),
               'DiaSolarSoc':fmt(b['soc_traction_final']*100,1)}
        text+='\n'.join('\\newcommand{\\'+k+'}{'+v+'}' for k,v in extra.items())+'\n'
    (ROOT/'relatorio/valores_revisao.tex').write_text(text)


def cables(c):
    spec=c['development']['cable_hv']
    model=yaml.safe_load((ROOT/'config/cabos_tracao_proposta.yaml').read_text())['model']
    bc=CondicoesContorno(**spec['contorno_projeto'])
    rows=[]
    for area in [120,150,185,240]:
        cable=_cabo_de_bitola(next(x for x in spec['bitolas'] if x['area_mm2']==area),model)
        for current in [100,200,300,350,382,425,450,489,525]:
            r=resolver_estacionario(cable,current,bc,nr=24,nt=48)
            rows.append({'area_mm2':area,'current_a':current,
                         'maximum_c':float(r['campo']['temperatura_k'].max()-273.15),
                         'energy_residual_w_m':r['residuo_w_m']})
    df=pd.DataFrame(rows);df.to_csv(OUT/'cabos_temperatura_corrente.csv',index=False)
    fig,axes=plt.subplots(1,2,figsize=(9,3.6),layout='constrained')
    for area,g in df.groupby('area_mm2'):
        axes[0].plot(g.current_a,g.maximum_c,marker='.',label=f'{area} mm²')
    axes[0].axhline(125,color='k',ls='--',label='critério 125 °C')
    for i in [382,489]:axes[0].axvline(i,color='gray',ls=':',lw=.8)
    axes[0].set(xlabel='Corrente RMS de fase [A]',ylabel='Temperatura máxima permanente [°C]')
    axes[0].legend(fontsize=7)
    # Comparação material a resistência igual a 20 °C, sem alegar ampacidade igual.
    cu,al=185.,185*28.2/17.2
    masses=[cu*1e-6*8960,al*1e-6*2700]
    axes[1].bar(['Cobre\n185 mm²',f'Alumínio\n{al:.1f} mm²'],masses,color=['#c77936','#868e96'])
    axes[1].set(ylabel='Massa de metal por metro [kg/m]',title='Mesma resistência elétrica a 20 °C')
    for j,m in enumerate(masses):axes[1].text(j,m+.03,f'{m:.3f} kg/m',ha='center',fontsize=8)
    fig.savefig(ROOT/'relatorio/figuras/revisao_corrente_material.png',dpi=160);plt.close(fig)
    return {'copper_area_mm2':cu,'aluminium_equal_resistance_area_mm2':al,
            'metal_masses_kg_m':masses,'mass_reduction_fraction':1-masses[1]/masses[0],
            'boundary':'same length and resistance at 20 C; bare conductor only; not equal ampacity',
            'source':'NEDKAB Copper-Aluminium factsheet 2021-09-01'}


def main():
    OUT.mkdir(exist_ok=True)
    c=config()
    inv=inventory()
    write_values(inv)
    print('inventory corrected', inv['layouts']['A_fixa'], flush=True)
    # Redireciona a comparação solar à pasta nova. Não regrava os resultados
    # auditados nem cria recibos de execução com nome espúrio.
    solar_study.carregar_configuracao=lambda root:c
    solar_study.diretorio_entregas=lambda root:OUT
    solar_study.main()
    old_e=gerar_figuras.E
    # A função solar usa também solar/resumo.json para ler somente a potência.
    (OUT/'solar').mkdir(exist_ok=True)
    (OUT/'solar/resumo.json').write_text((E/'solar/resumo.json').read_text())
    gerar_figuras.E=OUT
    gerar_figuras.solar()
    gerar_figuras.E=old_e
    gerar_figuras.motor()
    gerar_complementos_termicos.main()
    material=cables(c)
    daily=daily_solar(c)
    write_values(inv,daily)
    summary={'scenario':c['_execution']['scenario'],'scope':'report calculations; single new CFD reference',
             'inventory':inv,'conductor_material_comparison':material,'i27_solar_constructive':daily,
             'configuration_sha256':hashlib.sha256((ROOT/'config/parametros_globais.yaml').read_bytes()).hexdigest(),
             'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    (OUT/'correcoes.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')


if __name__=='__main__':main()
