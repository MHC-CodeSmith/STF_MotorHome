...

ROOT = Path(__file__).resolve().parents[1]
...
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
    ...
    speeds = np.asarray(speeds); times = np.asarray(times)
    first = speeds <= 90; extra = speeds >= 90
    ...
    v = np.linspace(15, 100, 171); curves = {}
    ...
    for factor, label, color in [(1, 'Referência', '#1f5fbf'), (.9, 'CdA reduzido em 10%', '#2b8a3e')]:
        values = [consumo_plano(speed, mass, factor*p['cd_range'][1], p['area_m2'],
                               p['crr_range'][1], p['rho_range'][1], .9, aux_traction_kw=.7)['kwh_km'] for speed in v]
        curves[str(factor)] = values
        ...

    trace_path = OUT/'viagem_era5_22.4_semanal1.csv'
    trace = pd.read_csv(trace_path); trace['date'] = pd.to_datetime(trace['date'])
    tail = trace[trace.elapsed_days >= trace.elapsed_days.max()-7]
    ...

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
    ...
