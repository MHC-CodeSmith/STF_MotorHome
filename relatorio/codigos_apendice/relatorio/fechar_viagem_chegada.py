...

ROOT = Path(__file__).resolve().parents[1]
...

OUT = ROOT / 'relatorio/dados_revisao/fechamento_viagem'


def main():
    ...
    parser.add_argument('--cache-potencias', type=Path)
    ...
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
    ...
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
        ...
        cases.append(result);traces.append(pd.DataFrame(trace))
        ...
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
    ...
    def fmt(value, digits=1): return f'{value:.{digits}f}'.replace('.', ',')
    values = {'ChegadaSeteMil': fmt(final['milestone_7000']['elapsed_days']),
              'ChegadaChuiDias': fmt(final['elapsed_days']),
              'ChegadaSocMin': fmt(100 * final['minimum_service_soc']),
              'ChegadaSocFinal': fmt(100 * final['soc_s_end']),
              'ChegadaVolante': fmt(final['totals_kwh_except_drive_h']['drive_h'], 2),
              'ChegadaData':pd.Timestamp(final['date_end']).strftime('%d/%m/%Y')}
    ...
