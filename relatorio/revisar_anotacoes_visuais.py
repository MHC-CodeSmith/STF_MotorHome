"""Figuras da revisão anotada: mesmos modelos e dados, sem nova campanha física.

A curva de aceleração integra o mesmo envelope do memorial com o raio de0,372m.
O diagnóstico ERA5 usa amostras horárias salvas e o último intervalo de5min;
não integra essas amostras como se fossem a energia exata de cada dia.
"""
import hashlib
import json
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

import matplotlib
matplotlib.use('Agg')
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.integrate import quad

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src'))
R = ROOT/'relatorio'
E = ROOT/'entregas/integrado_maxeon1560_cfd_modificado'
OUT = R/'dados_revisao'


def main():
    config = json.loads((E/'parametros_resolvidos.json').read_text())
    p = {k: v['value'] for k, v in config['parameters'].items()}
    geo = json.loads((E/'integracao/layouts_massas.json').read_text())['layouts']['A_fixa']['nominal']
    mass = geo['mass_kg']; x = geo['cg_x_m']; h = geo['cg_z_m']
    length = p['wheelbase_m']; gravity = 9.80665
    env = config['development']['performance_envelope']
    radius = .372; ratio = 10; gear_eta = .97; mu = .8

    def acceleration(v):
        resistance = p['crr_range'][1]*mass*gravity + .5*p['rho_range'][1]*p['cd_range'][1]*p['area_m2']*v*v
        motor = min(env['peak_torque_nm']*ratio*gear_eta/radius,
                    env['peak_motor_w']*gear_eta/max(v, .001))
        adhesion = (mu*gravity*(length-x)/length-resistance/mass)/(1+mu*h/length)
        return min((motor-resistance)/mass, adhesion)

    speeds = np.linspace(0, 100, 301)
    corner = env['peak_motor_w']*radius/(env['peak_torque_nm']*ratio)
    times = [quad(lambda v: 1/acceleration(v), 0, speed/3.6,
                  points=[corner] if speed/3.6 > corner else None, epsabs=1e-7)[0]
             for speed in speeds]
    t90 = float(np.interp(90, speeds, times)); t100 = times[-1]
    fig, ax = plt.subplots(figsize=(7.4, 3.8), layout='constrained')
    speeds = np.asarray(speeds); times = np.asarray(times)
    first = speeds <= 90; extra = speeds >= 90
    ax.plot(times[first], speeds[first], color='#1f5fbf', lw=2.3, label='Até o limitador de fábrica')
    ax.plot(times[extra], speeds[extra], color='#d9480f', lw=2.3, ls='--', label='Extensão teórica, sem limitador')
    ax.axhline(90, color='gray', lw=.8, ls=':')
    for tt, vv, offset in [(t90, 90, (-110, -25)), (t100, 100, (-100, 12))]:
        ax.scatter([tt], [vv], color='#222222', s=18, zorder=5)
        ax.annotate(f'0–{vv}: {tt:.1f} s'.replace('.', ','), (tt, vv),
                    xytext=offset, textcoords='offset points', arrowprops={'arrowstyle': '->'}, fontsize=9)
    ax.set(xlabel='Tempo [s]', ylabel='Velocidade [km/h]', xlim=(0, t100+.7), ylim=(0, 112))
    ax.grid(alpha=.2); ax.legend(loc='lower right', fontsize=8)
    fig.savefig(R/'figuras/i28_aceleracao.png', dpi=180); plt.close(fig)
    pd.DataFrame({'speed_kmh': speeds, 'time_s_without_limiter': times}).to_csv(OUT/'aceleracao_anotacoes.csv', index=False)

    from motorhome.reconciliacao import consumo_plano
    v = np.linspace(15, 100, 171); curves = {}
    fig, ax = plt.subplots(figsize=(7.4, 3.5), layout='constrained')
    for factor, label, color in [(1, 'Referência', '#1f5fbf'), (.9, 'CdA reduzido em 10%', '#2b8a3e')]:
        values = [consumo_plano(speed, mass, factor*p['cd_range'][1], p['area_m2'],
                               p['crr_range'][1], p['rho_range'][1], .9, aux_traction_kw=.7)['kwh_km'] for speed in v]
        curves[str(factor)] = values
        ax.plot(v, values, lw=2, label=label, color=color)
    ax.set(xlabel='Velocidade constante [km/h]', ylabel='Consumo na bateria [kWh/km]')
    ax.legend(); ax.grid(alpha=.2)
    fig.savefig(R/'figuras/revisao_arrasto_menos10.png', dpi=180); plt.close(fig)

    trace_path = OUT/'viagem_era5_22.4_semanal1.csv'
    trace = pd.read_csv(trace_path); trace['date'] = pd.to_datetime(trace['date'])
    tail = trace[trace.elapsed_days >= trace.elapsed_days.max()-7]
    fig, axes = plt.subplots(2, 1, figsize=(9, 5.2), sharex=True, layout='constrained')
    axes[0].plot(tail.date, tail.pv_kw, color='#e8590c', label='Geração FV amostrada')
    axes[0].plot(tail.date, tail.demand_services_kw, color='#555555', ls='--', label='Demanda da habitação')
    axes[0].set(ylabel='Potência [kW]'); axes[0].legend(fontsize=8)
    axes[1].plot(tail.date, 100*tail.soc_s, color='#1f5fbf')
    axes[1].axhline(20, color='gray', ls='--', label='Reserva 20%')
    axes[1].scatter([tail.date.iloc[-1]], [100*tail.soc_s.iloc[-1]], color='#c92a2a', zorder=5)
    axes[1].set(ylabel='SOC dos serviços [%]', xlabel='Data e hora local em 2025', ylim=(15, 104))
    axes[1].xaxis.set_major_formatter(mdates.DateFormatter('%d/%m', tz=ZoneInfo('America/Sao_Paulo')))
    axes[1].legend(fontsize=8)
    for ax in axes: ax.grid(alpha=.2)
    fig.savefig(R/'figuras/revisao_interrupcao_era5.png', dpi=180); plt.close(fig)

    result = json.loads((OUT/'viagem_geografica.json').read_text())
    failure = next(row for row in result['cases'] if row['weather']=='era5' and row['weekly_energy_pulse'] and row['speed_kmh']==22.4)
    days = trace.assign(day=trace.date.dt.strftime('%Y-%m-%d')).groupby('day').soc_s.agg(['min','max']).tail(9)
    receipt = {'acceleration': {'time_to90_s': t90, 'time_to100_without_limiter_s': t100, 'radius_m': radius},
               'drag_comparison': {'cd_factors': [1, .9], 'area_fixed_m2': p['area_m2'], 'mass_fixed_kg': mass,
                                   'eta_battery_wheels_fixed': .9, 'traction_aux_fixed_w': 700},
               'nominal_mission_driving_h': 7000/22.4,
               'era5_failure': {k: failure[k] for k in ['date_end','elapsed_days','distance_km','unserved_last_step_kwh','soc_s_end']},
               'era5_last_sample': tail.iloc[-1].drop('date').to_dict(),
               'service_soc_daily_sampled_extremes': days.to_dict('index'),
               'scope': 'Derived illustration from archived model and traces; not a new route or CFD simulation',
               'inputs_sha256': {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                                 for path in [E/'parametros_resolvidos.json', E/'integracao/layouts_massas.json',trace_path,Path(__file__)]}}
    (OUT/'revisao_anotacoes_visuais.json').write_text(json.dumps(receipt, indent=2, ensure_ascii=False)+'\n')
    print(json.dumps({'t90_s': t90, 't100_s_without_limiter': t100, 'unserved_last_step_wh': 1000*failure['unserved_last_step_kwh']}))


if __name__ == '__main__':
    main()
