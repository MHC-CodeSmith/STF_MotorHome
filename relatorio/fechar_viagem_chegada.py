"""Reexecuta a rota com portáteis a0°/45°N, conforme data e latitude.

Mesmo hardware, cargas, reservas e velocidade da referência. A operação final
inclui ventilação no orçamento DC explicitado em dimensionar_montagem.py.
Reconstituição solar histórica, não garantia de qualquer clima/terreno futuro.
"""
from pathlib import Path
import argparse
import hashlib
import json
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'relatorio'))
import revisar_viagem as reference

OUT = ROOT / 'relatorio/dados_revisao/fechamento_viagem'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache-potencias', type=Path)
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    nodes = pd.read_csv(reference.OUT / 'rota_fontes/nos_clima.csv')
    if args.cache_potencias and args.cache_potencias.exists():
        z = np.load(args.cache_potencias)
        times = pd.DatetimeIndex(z['time'])
        roof, old_port = z['roof'], z['port']
    else:
        times, roof, old_port = reference.powers(reference.OUT / 'clima', nodes, 5, 'era5')
        if args.cache_potencias:
            np.savez_compressed(args.cache_potencias, time=times.astype(str).to_numpy(dtype=str),
                                roof=roof, port=old_port)
    horizontal, sources = [], []
    for i in range(len(nodes)):
        weather = reference.read_weather(reference.OUT / 'clima', i)
        ht = pd.DatetimeIndex(weather['hourly']['time']).tz_localize(reference.ZONE)
        ghi = pd.Series(weather['hourly']['shortwave_radiation'], index=ht).reindex(times.ceil('h')).to_numpy(float)
        assert np.isfinite(ghi).all()
        # At tilt=0, POA=GHI; the azimuth has no effect. Same Faiman/PVWatts
        # parameters and 10% loss used in the baseline, without invented sun.
        cell = reference.pvlib.temperature.faiman(ghi, 25, 0, u0=25, u1=6.84)
        power = reference.pvlib.pvsystem.pvwatts_dc(ghi, cell, 1600, -.0039) * .9 / 1000
        horizontal.append(np.clip(power, 0, None))
        raw = json.dumps(weather, sort_keys=True).encode()
        sources.append({'node': i, 'weather_content_sha256': hashlib.sha256(raw).hexdigest()})
    horizontal = np.array(horizontal)
    # Existing AC appliance schedules, explicit48V fan and conservative DC
    # allocation. The full previous daily energy is preserved, including margin.
    source_profile=reference.E/'perfil_habitacao/por_aparelho.csv'
    by_load=pd.read_csv(source_profile)
    # Dinner is prepared before departure, never on the induction hob in motion.
    by_load.loc[(by_load.id=='inducao') & (by_load.hora_inicio>=18),'hora_inicio']=17
    profile=by_load[~by_load.id.isin(['lavagem','secagem','iluminacao_eletronicos_bombas'])].groupby('hora_inicio').potencia_retirada_banco_kw.sum().reindex(range(24)).to_numpy().copy()
    profile+=.016
    profile[18:22]+=.04/4/.9
    profile[[7,19]]+=.025/2/.9
    profile[18:20]+=.15/2/.9
    margin=.6/.9-(.384+.215/.9)
    profile+=margin/24
    assert abs(profile.sum()+2.29/.9/7-7.228825396825397)<1e-10
    pd.DataFrame({'hour':range(24),'service_base_kw':profile}).to_csv(OUT/'perfil_final_sem_lavanderia.csv',index=False)
    cases=[];traces=[]
    for name,portable,calendar,hourly in [
        ('referencia_45N',old_port,False,False),
        ('comparacao_horizontal',horizontal,False,False),
        ('calendario_media',old_port,True,False),
        ('adotado_0_45',old_port,True,True)]:
        result=reference.replay(times,roof,portable,nodes,22.4,5,True,
            portable_horizontal=horizontal if calendar else None,
            service_profile_kw=profile if hourly else None,
            laundry_start_hour=9 if hourly else 12)
        trace=result.pop('trace');result['policy']=name
        pd.DataFrame(trace).to_csv(OUT/(name+'.csv'),index=False)
        cases.append(result);traces.append(pd.DataFrame(trace))
        print(name,result['status'],result['elapsed_days'],result['distance_km'],flush=True)
    final = cases[3]
    assert final['status'] == 'chegada_chui'
    assert final['unserved_last_step_kwh'] == 0
    assert final['milestone_7000'] and final['minimum_service_soc'] >= .2 - 1e-9
    assert abs(final['energy_residual_kwh']) < 1e-6
    result = {'cases': cases, 'weather_sources': sources, 'step_min': 5,
              'installed_pv_wp': 3160, 'external_electricity_kwh': 0,
              'orientation_adopted': '0deg or45deg north selected at current location:45N iff declination-latitude>22.5deg; otherwise horizontal; parked only',
              'rooftop_cfd_geometry_changed': False,
              'loads_cut_to_force_arrival': False,
              'hourly_profile_source_sha256':hashlib.sha256(source_profile.read_bytes()).hexdigest(),
              'hourly_profile_base_kwh_day':float(profile.sum()),
              'weekly_laundry_kwh':2.29/.9,
              'daily_mean_services_kwh':float(profile.sum()+2.29/.9/7),
              'weekly_laundry_hours':'adopted:wash09-10,dry10-12 on day7;comparisons:uniform weekly pulse12-15',
              'dinner_prepared_before_driving':True,
              'dc_usage_budget': 'cabinet fan16W24h,LED40Wh,pump25Wh,electronics150Wh; within previous600Wh/day LV allocation',
              'source_configuration_sha256': hashlib.sha256((ROOT / 'config/parametros_globais.yaml').read_bytes()).hexdigest(),
              'replay_code_sha256': hashlib.sha256(Path(reference.__file__).read_bytes()).hexdigest(),
              'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    (OUT / 'resultados.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.5), layout='constrained')
    for frame, label, color in zip(traces, ['45°N, média (comparação)', 'Horizontal, média (comparação)', '0°/45°N, média (comparação)', '0°/45°N, perfil horário (adotado)'],
                                    ['#a35b4e', '#999999', '#477ca8', '#287f6e']):
        axes[0].plot(frame.elapsed_days, frame.distance_km, label=label, color=color)
        axes[1].plot(frame.elapsed_days, frame.soc_s * 100, color=color)
    axes[0].axhline(7000, ls=':', lw=.7, color='gray')
    axes[0].set(xlabel='Dias desde 21/06/2025', ylabel='Distância [km]')
    axes[0].legend(fontsize=8)
    axes[1].axhline(20, ls='--', color='gray', lw=.7)
    axes[1].set(xlabel='Dias desde 21/06/2025', ylabel='SOC dos serviços [%]')
    for ax in axes: ax.grid(alpha=.2)
    fig.savefig(ROOT / 'relatorio/figuras/viagem_chegada_chui.png', dpi=190)
    plt.close(fig)
    def fmt(value, digits=1): return f'{value:.{digits}f}'.replace('.', ',')
    values = {'ChegadaSeteMil': fmt(final['milestone_7000']['elapsed_days']),
              'ChegadaChuiDias': fmt(final['elapsed_days']),
              'ChegadaSocMin': fmt(100 * final['minimum_service_soc']),
              'ChegadaSocFinal': fmt(100 * final['soc_s_end']),
              'ChegadaVolante': fmt(final['totals_kwh_except_drive_h']['drive_h'], 2),
              'ChegadaData':pd.Timestamp(final['date_end']).strftime('%d/%m/%Y')}
    (ROOT / 'relatorio/valores_chegada.tex').write_text(
        '% Gerado por fechar_viagem_chegada.py\n' +
        ''.join('\\newcommand{\\' + key + '}{' + value + '}\n' for key, value in values.items()))


if __name__ == '__main__':
    main()
