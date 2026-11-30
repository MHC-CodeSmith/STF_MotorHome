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


def test_corrected_inventory_preserves_mass_and_transfers_the_battery_moment():
    j=json.loads((ROOT/'relatorio/dados_revisao/correcoes.json').read_text())['inventory']
    a=j['layouts']['A_fixa']
    assert a['mass_kg']==pytest.approx(4042.78262976)
    assert a['front_kg']+a['rear_kg']==pytest.approx(a['mass_kg'])
    assert a['cg_m'][2]-a['old_cg_m'][2]==pytest.approx(119.1*.32/a['mass_kg'])


def test_radiator_criterion_applies_to_cold_outlet_and_energy_drop():
    j=json.loads((ROOT/'relatorio/dados_termicos/resumo.json').read_text())
    extra=j['shared_loop_including_reducer_sensitivity']
    assert extra['inverter_cold_inlet_c']<65<extra['radiator_hot_inlet_c']
    assert extra['ua_for_65c_w_k']<1000
    assert j['ua_for_65c_w_k']<extra['ua_for_65c_w_k']
