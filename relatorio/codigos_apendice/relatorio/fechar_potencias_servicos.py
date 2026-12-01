...

ROOT = Path(__file__).resolve().parents[1]
...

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
    ...
    frame = pd.DataFrame(agenda)
    day = frame[(frame.laundry_envelope_w == 1500) & (frame.day == 7)]
    ...
