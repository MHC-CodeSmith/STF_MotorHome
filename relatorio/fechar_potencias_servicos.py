"""Verifica o envelope de potência e a agenda semanal do modelo de habitação.

As potências de projeto são hipóteses explícitas, fundamentadas por comparável
RV. Não são medições de partida nem seleção de uma versão comercial de220V.
O balanço energético e o dimensionamento de potência são verificações distintas.
"""
from pathlib import Path
import copy
import hashlib
import itertools
import json
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from motorhome.protecoes import alocar_picos

OUT = ROOT / 'relatorio/dados_revisao/potencias_servicos_finais'


def calculate():
    cfg = yaml.safe_load((ROOT / 'config/parametros_globais.yaml').read_text())
    loads = cfg['development']['electrical_detail']['load_scenarios']
    results, agenda = [], []
    for laundry_w in [1300, 1500, 2000]:
        entries = copy.deepcopy(loads)
        laundry = next(x for x in entries if x['id'] == 'lavagem')
        laundry.update(w=laundry_w, va=laundry_w / .8,
                       status='envelope_assumido_nao_partida_medida')
        for mask, stage in itertools.product(itertools.product([False, True], repeat=6), range(4)):
            requested = [x for x, use in zip(entries, mask) if use]
            result = alocar_picos(requested, stage, 3700, 5000)
            results.append({'laundry_envelope_w': laundry_w,
                            'requested': ','.join(x['id'] for x in requested),
                            'stage': stage, **result})
        for day, hour in itertools.product(range(7), range(24)):
            names = ['geladeira', 'tomadas']
            if hour in [8, 12, 17]:
                names.append('cooktop')
            if hour in [13, 14, 15]:
                names.append('hvac')
            if hour in [18, 19]:
                names.append('boiler')
            if day == 6 and 9 <= hour < 12:
                names.append('lavagem')
            requested = [x for x in entries if x['id'] in names]
            result = alocar_picos(requested, 0, 3700, 5000)
            assert not result['rejected'], (day, hour, result)
            assert set(result['accepted']) == set(names)
            agenda.append({'laundry_envelope_w': laundry_w, 'day': day + 1,
                           'hour': hour, 'w': result['w'], 'va': result['va'],
                           'laundry_phase': ('wash' if hour == 9 else 'dry')
                           if day == 6 and 9 <= hour < 12 else '',
                           'all_requested_served': True})
    assert len(results) == 768 and len(agenda) == 504
    nominal = [x for x in agenda if x['laundry_envelope_w'] == 1500]
    maximum = max(x['w'] for x in agenda)
    max_va = max(x['va'] for x in agenda)
    assert maximum < 3700 and max_va < 5000
    assert sum(bool(x['laundry_phase']) for x in nominal) == 3
    report = {
        'case_count': len(results), 'scheduled_cases': len(agenda),
        'inverter_limits': {'w_at_40c': 3700, 'va': 5000},
        'laundry_design': {'nominal_envelope_w': 1500, 'assumed_minimum_pf': .8,
                           'sensitivity_w': [1300, 1500, 2000],
                           'energy_wash_kwh': .29, 'energy_dry_kwh': 2,
                           'cycle_energy_is_assumed': True,
                           'weekly_hours': 'day7,wash09-10,dry10-12',
                           'commercial_120v_unit_selected_for_220v': False},
        'nominal_schedule_max_w': max(x['w'] for x in nominal),
        'nominal_schedule_max_va': max(x['va'] for x in nominal),
        'sensitivity_schedule_max_w': maximum,
        'sensitivity_schedule_max_va': max_va,
        'all_scheduled_loads_accepted': True,
        'weekly_phases_completed': 3,
        'physical_startup_measurement': False,
        'reference': {
            'product': 'Splendide WDV2200XCD, RV/Marine,120V',
            'datasheet_maximum_absorbed_w': 1300,
            'manual_current_a': 12.5,
            'urls': ['https://www.splendide.com/downloads/WDV2200XCD_DataSheet.pdf',
                     'https://www.splendide.com/downloads/WDV2200XCD_IOM.pdf']},
        'scope': 'Electrical envelope and weekly operating hypothesis of the220V functional model; not certification or measured cycle consumption of the120V comparable.',
        'configuration_sha256': hashlib.sha256((ROOT / 'config/parametros_globais.yaml').read_bytes()).hexdigest(),
    }
    return report, results, agenda


def main():
    report, results, agenda = calculate()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / 'resultados.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    pd.DataFrame(results).to_csv(OUT / 'varredura_768.csv', index=False)
    pd.DataFrame(agenda).to_csv(OUT / 'agenda_semanal.csv', index=False)
    frame = pd.DataFrame(agenda)
    day = frame[(frame.laundry_envelope_w == 1500) & (frame.day == 7)]
    fig, ax = plt.subplots(figsize=(8, 3), layout='constrained')
    ax.step(day.hour, day.w, where='post', label='Envelope de potência ativa [W]')
    ax.step(day.hour, day.va, where='post', label='Envelope aparente [VA]')
    ax.axhline(3700, ls='--', color='#777777', label='Limite ativo a 40 °C: 3700 W')
    ax.axhline(5000, ls=':', color='#777777', label='Limite aparente: 5000 VA')
    ax.axvspan(9, 12, color='#e6c46b', alpha=.25, label='Lavanderia semanal')
    ax.set(xlim=(0, 24), ylim=(0, 5500), xlabel='Hora do sétimo dia',
           ylabel='Potência [W] / aparente [VA]')
    ax.legend(fontsize=8, loc='upper left', ncols=2)
    ax.grid(alpha=.2)
    fig.savefig(ROOT / 'relatorio/figuras/servicos_potencia_agenda.png', dpi=190)
    plt.close(fig)
    print(json.dumps(report, ensure_ascii=False))


if __name__ == '__main__':
    main()
