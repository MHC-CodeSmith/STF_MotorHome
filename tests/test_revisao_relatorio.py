"""Verificações dos acréscimos de integração da revisão de novembro.

Asserções físicas: conservação, reservas, agenda e comparação controlada.
Não certificam componentes reais nem dependem da internet.
"""
import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('revisar_viagem',ROOT/'relatorio/revisar_viagem.py')
trip=importlib.util.module_from_spec(spec)
spec.loader.exec_module(trip)


def synthetic(days=7,roof_kw=1):
    t=pd.date_range('2025-06-21 00:30',periods=days*24,freq='h',tz=trip.ZONE)
    nodes=pd.DataFrame({'distance_km':[0.,7511.]})
    roof=np.full((2,len(t)),roof_kw,dtype=float)
    return t,roof,np.zeros_like(roof),nodes


def test_trip_conserves_energy_and_never_charges_while_driving():
    r=trip.replay(*synthetic(),speed=40,step=60,target=1e6)
    assert abs(r['energy_residual_kwh'])<1e-8
    assert r['max_driving_h_day']<=8+1e-9
    assert all(not x['driving_h_interval'] or x['traction_solar_kwh_interval']==0 for x in r['trace'])
    assert min(x['soc_s'] for x in r['trace'])>=.2-1e-9
    assert min(x['soc_t'] for x in r['trace'])>=.1-1e-9


def test_weekly_pulse_preserves_the_weekly_energy_budget():
    a=trip.replay(*synthetic(),speed=40,step=60,target=1e6,weekly=False)
    b=trip.replay(*synthetic(),speed=40,step=60,target=1e6,weekly=True)
    assert a['status']==b['status']=='horizonte'
    assert a['totals_kwh_except_drive_h']['service_out']==pytest.approx(b['totals_kwh_except_drive_h']['service_out'],abs=1e-9)
    assert max(x['demand_services_kw'] for x in b['trace'])>2*max(x['demand_services_kw'] for x in a['trace'])


def test_dark_weather_stops_at_service_reserve_and_reports_unserved_energy():
    r=trip.replay(*synthetic(roof_kw=0),speed=40,step=60,target=1e6)
    assert r['status']=='reserva_servicos'
    assert r['soc_s_end']==pytest.approx(.2)
    assert r['unserved_last_step_kwh']>0
    assert r['distance_km']<=88.2/.227+1e-9


def test_solar_schedule_comparison_really_keeps_orientation_fixed():
    j=json.loads((ROOT/'relatorio/dados_revisao/p5_geracao_portateis/resumo.json').read_text())
    cases=[c for c in j['casos'].values() if c['portateis_kwh']>0]
    assert {(c['portateis_tilt_deg'],c['portateis_azimute_deg']) for c in cases}=={(45,0)}
    assert j['casos']['conducao_08_16']['total_kwh']==pytest.approx(6.209367706,abs=1e-7)


def test_corrected_inventory_preserves_mass_and_transfers_equipment_moments():
    j=json.loads((ROOT/'relatorio/dados_revisao/correcoes.json').read_text())['inventory']
    a=j['layouts']['A_fixa']
    assert a['mass_kg']==pytest.approx(4042.78262976)
    assert a['front_kg']+a['rear_kg']==pytest.approx(a['mass_kg'])
    assert a['cg_m'][2]-a['old_cg_m'][2]==pytest.approx((119.1*.32-31*.025)/a['mass_kg'])


def test_radiator_criterion_applies_to_cold_outlet_and_energy_drop():
    j=json.loads((ROOT/'relatorio/dados_termicos/resumo.json').read_text())
    extra=j['shared_loop_including_reducer_sensitivity']
    assert extra['inverter_cold_inlet_c']<65<extra['radiator_hot_inlet_c']
    assert extra['ua_for_65c_w_k']<1000
    assert j['ua_for_65c_w_k']<extra['ua_for_65c_w_k']


def test_calendar_orientation_uses_current_position_instead_of_blending_supports():
    # Artificial radiation, solely to isolate the discrete control decision.
    # After eight driving hours the van is halfway between unlike latitude nodes.
    t = pd.date_range('2025-12-21 18:30', periods=19, freq='h', tz=trip.ZONE)
    nodes = pd.DataFrame({'distance_km': [0., 358.4],
                          'latitude_deg': [-1.5, -60.]})
    roof = np.zeros((2, len(t)))
    tilted = np.zeros_like(roof)
    horizontal = np.zeros_like(roof)
    tilted[:, -1] = 1.
    horizontal[:, -1] = 2.
    result = trip.replay(t, roof, tilted, nodes, speed=22.4, step=60,
                         target=1e6, portable_horizontal=horizontal)
    assert result['distance_km'] == pytest.approx(179.2)
    assert result['totals_kwh_except_drive_h']['pv'] == pytest.approx(2.)
    assert abs(result['energy_residual_kwh']) < 1e-8


def test_adopted_historical_route_arrives_with_energy_and_driving_limits():
    data = json.loads((ROOT / 'relatorio/dados_revisao/fechamento_viagem/resultados.json').read_text())
    result = next(row for row in data['cases'] if row['policy'] == 'adotado_0_45')
    assert result['status'] == 'chegada_chui'
    assert result['distance_km'] == pytest.approx(7511.282108637341)
    assert result['milestone_7000']['elapsed_days'] < result['elapsed_days']
    assert result['minimum_service_soc'] >= .2
    assert result['minimum_traction_soc'] >= .1 - 1e-9
    assert result['unserved_last_step_kwh'] == 0
    assert result['max_driving_h_day'] <= 8 + 1e-9
    totals = result['totals_kwh_except_drive_h']
    assert totals['drive_h'] == pytest.approx(result['distance_km'] / 22.4)
    incoming = 98 + 14.4 + totals['pv']
    outgoing = (result['soc_t_end'] * 98 + result['soc_s_end'] * 14.4
                + totals['traction_out'] + totals['service_out']
                + totals['loss'] + totals['curtail'])
    assert incoming == pytest.approx(outgoing, abs=1e-6)
    assert data['external_electricity_kwh'] == 0
    assert not data['loads_cut_to_force_arrival']


def test_closed_installation_respects_force_balance_heat_and_access():
    data = json.loads((ROOT / 'relatorio/dados_revisao/fechamento_montagem/resultados.json').read_text())
    retention = data['retention']
    center = np.array(retention['load_resultant_cg_m'])
    vectors = np.array(retention['anchors_m']) - center
    directions = vectors / np.linalg.norm(vectors, axis=1)[:, None]
    assert len(retention['cases']) == 48
    for case in retention['cases']:
        tensions = np.array(case['tensions_n'])
        angle = np.deg2rad(case['angle_deg'])
        applied = 84 * 9.80665 * 5 * np.array([np.cos(angle), np.sin(angle)])
        assert np.max(abs(directions[:, :2].T @ tensions + applied)) < 1e-5
        assert tensions.min() >= 0
        assert tensions.max() <= 8000
    assert retention['bolt_combined_utilization'] < 1
    assert retention['backing_plate_yield_utilization'] < 1
    fan = data['ventilation']
    flow = min(point['flow_m3_h'] for point in fan['operating_points']) / 3600
    assert 1.1 * 1005 * flow * 10 > 4000 * (1 / .9 - 1) + 16
    assert fan['bank_dc_daily_budget_kwh'] <= .6 / .9
    assert data['assembly']['body_to_beam_after_m'] >= .1
    assert data['assembly']['service_envelope_collisions_after'] == []
    assert not data['physical_tests_performed']


def test_hourly_services_keep_weekly_energy_and_serve_every_interval():
    data = json.loads((ROOT / 'relatorio/dados_revisao/fechamento_viagem/resultados.json').read_text())
    profile = pd.read_csv(ROOT / 'relatorio/dados_revisao/fechamento_viagem/perfil_final_sem_lavanderia.csv')
    assert list(profile.hour) == list(range(24))
    assert profile.service_base_kw.min() >= .016
    mean = profile.service_base_kw.sum() + 2.29 / .9 / 7
    assert mean == pytest.approx(7.228825396825397)
    assert data['daily_mean_services_kwh'] == pytest.approx(mean)
    assert data['dinner_prepared_before_driving']
    final = next(case for case in data['cases'] if case['policy'] == 'adotado_0_45')
    assert final['hourly_services']
    result = trip.replay(*synthetic(roof_kw=5), speed=22.4, step=60,
                         target=1e6, weekly=True,
                         service_profile_kw=profile.service_base_kw.to_numpy())
    assert result['status'] == 'horizonte'
    assert result['totals_kwh_except_drive_h']['service_out'] == pytest.approx(mean * 7)
    assert result['unserved_last_step_kwh'] == 0
    assert abs(result['energy_residual_kwh']) < 1e-8
