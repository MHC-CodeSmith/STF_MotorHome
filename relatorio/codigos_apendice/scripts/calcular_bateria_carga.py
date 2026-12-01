...


def main():
    ...
    p.add_argument('--config', type=Path, default=Path('config/bateria_termica_proposta.yaml'))
    p.add_argument('--destino', type=Path, required=True)
    ...
    cfg = yaml.safe_load(args.config.read_text())
    c = cfg['assumed'] | cfg['official']
    ...
    nominal, sensitivity, convergence = [], [], []
    ...
    for power in cfg['official']['charger_powers_w']:
        r = resolver(c, power)
        h = r.pop('history')
        nominal.append({'requested_power_w': power, **r})
        with (args.destino/f'historico_{power//1000}kw.csv').open('w') as f:
            w = csv.DictWriter(f, list(h[0]), lineterminator='\n'); w.writeheader(); w.writerows(h)
        time = np.array([row['time_s'] for row in h])/3600
        ...
        ref = resolver(c, power, rtol=1e-10, max_step_s=5)
        for step in [120, 60, 30]:
            rc = resolver(c, power, rtol=1e-7, max_step_s=step)
            convergence.append({'power_w': power, 'max_step_s': step,
                                'duration_error_to_reference_s': abs(rc['duration_s']-ref['duration_s']),
                                'temperature_error_to_reference_k': abs(rc['final_battery_k']-ref['final_battery_k'])})
        for resistance in cfg['sensitivities']['resistance_ref_ohm']:
            for entropy in cfg['sensitivities']['pack_entropy_v_k']:
                rs = resolver(c | {'resistance_ref_ohm': resistance, 'pack_entropy_v_k': entropy}, power)
                rs.pop('history')
                sensitivity.append({'power_w': power, 'resistance_ref_ohm': resistance, 'entropy_v_k': entropy, **rs})
        adiabatic = resolver(c | {'battery_coolant_ua_w_k': 0, 'cooler_ambient_ua_w_k': 0}, power)
        adiabatic.pop('history')
        sensitivity.append({'power_w': power, 'resistance_ref_ohm': c['resistance_ref_ohm'],
                            'entropy_v_k': c['pack_entropy_v_k'], **adiabatic, 'case': 'adiabatic'})
    ...
    for name, rows in [('sensibilidade.csv', sensitivity), ('convergencia.csv', convergence)]:
        keys = list(dict.fromkeys(key for row in rows for key in row))
        with (args.destino/name).open('w') as f:
            w = csv.DictWriter(f, keys, lineterminator='\n'); w.writeheader(); w.writerows(rows)
    summary = {'status': cfg['status'], 'revision': cfg['revision'], 'nominal': nominal,
               'generated_utc': datetime.now(timezone.utc).isoformat(), 'convergence': convergence,
               'sources': cfg['sources'], 'limits': cfg['limits'],
               'inputs_sha256': {str(f): hashlib.sha256(f.read_bytes()).hexdigest() for f in
                                [args.config, Path(__file__), Path('src/motorhome/bateria_carga.py')]}}
    ...
