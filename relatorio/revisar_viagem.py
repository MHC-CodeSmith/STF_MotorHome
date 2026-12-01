"""I29: comparação geográfica/cronológica da arquitetura vigente.

Reconstituição ERA5 em 14 nós, 21/06/2025--26/10/2026; sem previsões.
Conserva consumo em pista plana para isolar o efeito solar. Não é roteador,
não executa o simulador histórico de outra arquitetura, não otimiza toda a missão.
Requer internet somente no primeiro --obter-clima. Cache fora dos dados do projeto
é aceito por --cache. Respostas e hashes são preservados.
"""
import argparse
import hashlib
import gzip
import json
import sys
import urllib.parse
import urllib.request
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pvlib

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(Path(__file__).resolve().parent)]
from motorhome.reconciliacao import consumo_plano
from referencia_atual import E

OUT=ROOT/'relatorio/dados_revisao'
START='2025-06-21'; END='2026-10-26'; ZONE='America/Sao_Paulo'


def nominal_speed():
    result=json.loads((E/'i29_fechamento/resumo.json').read_text())
    return next(r['speed_kmh'] for r in result['leaders_stage_b_1min'] if r['reserve_traction']==.1)


def read_weather(cache,index):
    path=cache/f'era5_{index:02d}.json'
    raw=path.read_bytes() if path.exists() else gzip.decompress(path.with_suffix('.json.gz').read_bytes())
    return json.loads(raw)


def get_weather(cache,nodes):
    cache.mkdir(parents=True,exist_ok=True);manifest=[]
    for i,n in nodes.iterrows():
        query=dict(latitude=n.latitude_deg,longitude=n.longitude_deg,start_date=START,end_date=END,
                   hourly='shortwave_radiation,direct_normal_irradiance,diffuse_radiation',
                   timezone=ZONE,models='era5')
        url='https://archive-api.open-meteo.com/v1/archive?'+urllib.parse.urlencode(query)
        path=cache/f'era5_{i:02d}.json'
        if not path.exists():
            with urllib.request.urlopen(url,timeout=120) as response:raw=response.read()
            j=json.loads(raw)
            if 'hourly' not in j:raise ValueError(j)
            path.write_bytes(raw)
        j=json.loads(path.read_text()); h=j['hourly']
        if any(v is None for k in ['shortwave_radiation','direct_normal_irradiance','diffuse_radiation'] for v in h[k]):
            raise ValueError(f'Missing weather: node {i}; no filling with a clear day')
        manifest.append({'node':i,'distance_km':float(n.distance_km),'url':url,
                         'bytes':path.stat().st_size,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
                         'file':path.name,'source':'ERA5 via Open-Meteo; CC BY 4.0',
                         'accessed':'2026-11-29'})
        print(f'weather {i+1}/{len(nodes)} verified',flush=True)
    (OUT/'clima_manifesto.json').write_text(json.dumps(manifest,indent=2)+'\n')


def powers(cache,nodes,step,weather):
    """Hourly weather represents preceding hour, solar geometry at its midpoint.

    Irradiance is held at the hourly mean in subintervals; no claim of resolving
    5-minute clouds. Cell temperature uses prescribed 25 C and zero wind in
    both cases, isolating the radiation change. Faiman & PVWatts match baseline.
    """
    t=pd.date_range(START, pd.Timestamp(END)+pd.Timedelta(days=1),freq=f'{step}min',tz=ZONE,inclusive='left')
    t=t+pd.Timedelta(minutes=step/2)
    t=t[:-int(60/step)]  # última hora não coberta: não preencher dados ausentes
    roof=[];port=[]
    for i,n in nodes.iterrows():
        meta=read_weather(cache,i)
        altitude=float(meta['elevation'])
        loc=pvlib.location.Location(n.latitude_deg,n.longitude_deg,ZONE,altitude=altitude)
        if weather=='era5':
            j=meta
            ht=pd.DatetimeIndex(j['hourly']['time']).tz_localize(ZONE)
            # The label 01:00 describes the mean over 00:00--01:00.
            # For each step, use the interval's ending hour, not its beginning.
            labels=t.ceil('h')
            series={k:pd.Series(j['hourly'][name],index=ht).reindex(labels).to_numpy(float)
                    for k,name in [('ghi','shortwave_radiation'),('dni','direct_normal_irradiance'),('dhi','diffuse_radiation')]}
            # Last hour is outside the archived range; omit it identically in
            # both scenarios rather than synthesize radiation values.
            if any(np.isnan(x).any() for x in series.values()):
                raise ValueError('Irradiância ausente na janela usada')
        else:
            cs=loc.get_clearsky(t)
            series={k:cs[k].to_numpy() for k in ['ghi','dni','dhi']}
        pos=loc.get_solarposition(t)
        arrays=[]
        for tilt,wp,gamma in [(0,1560,-.0027),(45,1600,-.0039)]:
            ir=pvlib.irradiance.get_total_irradiance(tilt,0,pos.apparent_zenith,pos.azimuth,
                         **series,albedo=.2)['poa_global'].fillna(0).clip(lower=0)
            cell=pvlib.temperature.faiman(ir,25,0,u0=25,u1=6.84)
            power=pvlib.pvsystem.pvwatts_dc(ir,cell,wp,gamma)*.9/1000
            arrays.append(power.to_numpy())
        roof.append(arrays[0]);port.append(arrays[1])
        print(f'{weather} PV {i+1}/{len(nodes)}',flush=True)
    return t,np.array(roof),np.array(port)


def replay(t,roof,port,nodes,speed,step,weekly=False,threshold=.38,eta=.9,target=7511.282108637341,extra_service_kw=0,portable_horizontal=None,service_profile_kw=None,laundry_start_hour=12):
    dt=step/60;T=98.;S=14.4;d=0.;rt=9.8;rs=2.88
    c=json.loads((ROOT/'entregas/integrado_maxeon1560_cfd_modificado/parametros_resolvidos.json').read_text())
    p={k:v['value'] for k,v in c['parameters'].items()}
    e=consumo_plano(speed,p['assembled_typical_mass_kg'],p['cd_range'][1],p['area_m2'],
                   p['crr_range'][1],p['rho_range'][1],p['eta_traction_range'][1],
                   aux_traction_kw=p['traction_aux_assumed_w']/1000)['kwh_km']
    mean=sum(l['energy_ac_or_dc_kwh_day']['base']/(p['eta_inverter'] if l['side']=='AC' else p['eta_lv']) for l in c['loads'])+p['inverter_idle_w']*24/1000
    weekly_cycle=2.29/.9
    base=mean-weekly_cycle/7
    totals=dict.fromkeys(['pv','traction_in','service_in','traction_out','service_out','loss','curtail','drive_h'],0.)
    trace=[];drives={};milestone=None;status='horizonte';unserved=0.;max_res=0.
    distances=nodes.distance_km.to_numpy(); minimum_service_soc=1.;minimum_traction_soc=1.
    for k,stamp in enumerate(t):
        hour=stamp.hour+stamp.minute/60+stamp.second/3600
        day=int((stamp.normalize()-t[0].normalize()).days)
        planned=(hour>=18 or hour<2) and (day>0 or hour>=18)
        drive=min(speed*dt,target-d,max(0,T-rt)/e) if planned else 0.
        moving=drive>1e-9
        deployed=(2.5<=hour<17.5) # planned window; 30 min setup/retrieval
        j=min(max(int(np.searchsorted(distances,d)-1),0),len(distances)-2)
        f=np.clip((d-distances[j])/(distances[j+1]-distances[j]),0,1)
        r=roof[j,k]*(1-f)+roof[j+1,k]*f
        po=port[j,k]*(1-f)+port[j+1,k]*f
        if portable_horizontal is not None:
            latitude=nodes.latitude_deg.iloc[j]*(1-f)+nodes.latitude_deg.iloc[j+1]*f
            declination=23.45*np.sin(np.deg2rad(360*(284+stamp.day_of_year)/365))
            # Select one physically achievable orientation at the current
            # position, never interpolate two different support settings.
            if declination-latitude<=22.5:
                po=portable_horizontal[j,k]*(1-f)+portable_horizontal[j+1,k]*f
        pv=(r+(po if deployed and not moving else 0))*dt
        need=mean*dt/24
        if weekly:
            # Explicit weekly pulse of the existing assumed energy. This is an
            # energy stress test, not proof of appliance instantaneous power.
            need=base*dt/24+(weekly_cycle/3*dt if day%7==6 and 12<=hour<15 else 0)
        if service_profile_kw is not None:
            need=float(service_profile_kw[stamp.hour])*dt
            if weekly and day%7==6:
                need+=(.29/p['eta_inverter']*dt if laundry_start_hour<=hour<laundry_start_hour+1
                       else (1/p['eta_inverter']*dt if laundry_start_hour+1<=hour<laundry_start_hour+3 else 0))
        need+=extra_service_kw*dt
        service_pv=min(pv,max(0,14.4-S+need)/.95)
        service_in=service_pv*.95
        extra=pv-service_pv
        proposed=extra*eta if not moving and extra*eta/dt>=threshold else 0
        accepted=min(proposed,98-T+drive*e)
        # Loss applied to all proposed conversion; refused battery energy
        # appears as curtailment, exactly as in the reference dispatcher.
        loss=service_pv-service_in+(extra*(1-eta) if proposed else 0)
        curtail=(extra-proposed-loss+(service_pv-service_in))+(proposed-accepted)
        consumed=min(need,max(0,S+service_in-rs))
        before=T+S
        T+=accepted-drive*e;S+=service_in-consumed;d+=drive
        minimum_service_soc=min(minimum_service_soc,S/14.4)
        minimum_traction_soc=min(minimum_traction_soc,T/98)
        residual=before+pv-T-S-drive*e-consumed-loss-curtail
        max_res=max(max_res,abs(residual))
        for key,val in [('pv',pv),('traction_in',accepted),('service_in',service_in),('traction_out',drive*e),
                        ('service_out',consumed),('loss',loss),('curtail',curtail),('drive_h',drive/speed)]:totals[key]+=val
        drives[day]=drives.get(day,0)+drive/speed
        if d>=7000 and milestone is None:milestone={'elapsed_days':(k+1)*dt/24,'date':stamp.isoformat()}
        if k%max(1,int(60/step))==0 or consumed<need-1e-8 or d>=target-1e-8:
            trace.append({'elapsed_days':(k+1)*dt/24,'date':stamp.isoformat(),'distance_km':d,'soc_t':T/98,'soc_s':S/14.4,
                          'pv_kw':pv/dt,'demand_services_kw':need/dt,
                          'driving_h_interval':drive/speed,'traction_solar_kwh_interval':accepted})
        if consumed<need-1e-8:
            status='reserva_servicos';unserved=need-consumed;break
        if d>=target-1e-8:status='chegada_chui';break
    closed=112.4+totals['pv']-T-S-totals['traction_out']-totals['service_out']-totals['loss']-totals['curtail']
    assert abs(closed)<1e-6 and max_res<1e-8
    assert T>=rt-1e-9 and S>=rs-1e-9 and max(drives.values())<=8+1e-8
    return {'speed_kmh':speed,'weekly_energy_pulse':weekly,'min_dc_output_kw':threshold,'eta_dc':eta,
            'extra_service_kw':extra_service_kw,'hourly_services':service_profile_kw is not None,'minimum_service_soc':minimum_service_soc,
            'minimum_traction_soc':minimum_traction_soc,'status':status,'elapsed_days':(k+1)*dt/24,'distance_km':d,'date_end':stamp.isoformat(),
            'milestone_7000':milestone,'soc_t_end':T/98,'soc_s_end':S/14.4,'max_driving_h_day':max(drives.values()),
            'energy_residual_kwh':closed,'max_step_residual_kwh':max_res,'unserved_last_step_kwh':unserved,
            'totals_kwh_except_drive_h':totals,'trace':trace}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache',type=Path,required=True)
    parser.add_argument('--obter-clima',action='store_true')
    args=parser.parse_args()
    nodes=pd.read_csv(OUT/'rota_fontes/nos_clima.csv')
    if args.obter_clima:get_weather(args.cache,nodes)
    results=[]
    for weather in ['clear','era5']:
        t,roof,port=powers(args.cache,nodes,5,weather)
        for speed in [nominal_speed(),40,80]:
            for weekly in [False,True]:
                r=replay(t,roof,port,nodes,speed,5,weekly)
                trace=r.pop('trace')
                r['weather']=weather
                pd.DataFrame(trace).to_csv(OUT/f'viagem_{weather}_{speed}_semanal{int(weekly)}.csv',index=False)
                results.append(r)
                print(json.dumps(r),flush=True)
    result={'source':'ERA5 via Open-Meteo','start_date':START,'end_date':END,'step_min':5,
            'configuration_sha256':hashlib.sha256((ROOT/'config/parametros_globais.yaml').read_bytes()).hexdigest(),
            'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            'nodes':14,'target_route_km':float(nodes.distance_km.max()),'cases':results,
            'controls':'flat road; 25 C/zero wind; same loads, orientation45N, schedule18-02 and Cd; no external electricity',
            'scope':'controlled policies, not global time optimization; raw hourly radiation, no subhourly cloud prediction'}
    (OUT/'viagem_geografica.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    write_tables(result)
    fig,axes=plt.subplots(1,2,figsize=(9,3.5),layout='constrained')
    for weather,color in [('clear','#e8590c'),('era5','#1f5fbf')]:
        df=pd.read_csv(OUT/f'viagem_{weather}_{nominal_speed()}_semanal1.csv')
        axes[0].plot(df.elapsed_days,df.distance_km,label=weather,color=color)
        axes[1].plot(df.elapsed_days,df.soc_s*100,label=weather,color=color)
    axes[0].set(xlabel='Dias desde 21/06/2025',ylabel='Distância [km]')
    axes[1].set(xlabel='Dias desde 21/06/2025',ylabel='SOC dos serviços [%]')
    axes[1].axhline(20,color='k',ls='--',lw=.8)
    for ax in axes:ax.legend();ax.grid(alpha=.2)
    fig.savefig(ROOT/'relatorio/figuras/revisao_viagem_geografica.png',dpi=170);plt.close(fig)


def write_tables(result):
    def fmt(x,n=1):return f'{x:.{n}f}'.replace('.',',')
    rows=[]
    for r in result['cases']:
        if not r['weekly_energy_pulse']:continue
        climate='Céu limpo, data/local variáveis' if r['weather']=='clear' else 'ERA5, data/local variáveis'
        milestone=fmt(r['milestone_7000']['elapsed_days']) if r['milestone_7000'] else 'não atingiu'
        status='Chuí' if r['status']=='chegada_chui' else 'reserva dos serviços'
        rows.append(f"{climate} & {fmt(r['speed_kmh'])} & {milestone} & {fmt(r['elapsed_days'])} & {fmt(r['distance_km'],0)} & {status} \\\\")
    text=r'''\begin{table}[htbp]\centering\small
\caption{Viagem geográfica, mesma janela 18--02h e reservas 10/20\%; ciclo semanal concentrado. O dia final inclui as paradas e registra a chegada ou a interrupção indicada na última coluna.}
\label{tab:viagem_geo}
\begin{tabular}{p{3.3cm}rrrrp{2.3cm}}
\toprule
Radiação & $v$ [km/h] & 7000 km [dias] & \shortstack{Dia da chegada\\ou interrupção [dias]} & Distância [km] & Evento final \\
\midrule
'''+ '\n'.join(rows)+r'''
\bottomrule\end{tabular}\end{table}
'''
    (ROOT/'relatorio/tabela_viagem_geografica.tex').write_text(text)
    case=lambda weather,weekly:next(r for r in result['cases'] if r['weather']==weather and r['weekly_energy_pulse']==weekly and r['speed_kmh']==nominal_speed())
    clear=case('clear',True);real=case('era5',True);mean=case('era5',False)
    values={'GeoClearDias':fmt(clear['milestone_7000']['elapsed_days']),
            'GeoClearChui':fmt(clear['elapsed_days']),'GeoEraDias':fmt(real['elapsed_days']),
            'GeoEraKm':fmt(real['distance_km'],0),'GeoEraMediaDias':fmt(mean['elapsed_days']),
            'GeoEraMediaKm':fmt(mean['distance_km'],0)}
    (ROOT/'relatorio/valores_viagem_revisao.tex').write_text('% Gerado por revisar_viagem.py\n'+'\n'.join('\\newcommand{\\'+k+'}{'+v+'}' for k,v in values.items())+'\n')


if __name__=='__main__':main()
