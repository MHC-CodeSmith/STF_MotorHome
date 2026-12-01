"""Aceitação da rotina semanal: potência, energia e execução dos serviços."""
import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('trip_schedule', ROOT / 'relatorio/revisar_viagem.py')
trip = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(trip)


def test_weekly_schedule_serves_every_phase_inside_both_power_limits():
    directory = ROOT / 'relatorio/dados_revisao/potencias_servicos_finais'
    data = json.loads((directory / 'resultados.json').read_text())
    schedule = pd.read_csv(directory / 'agenda_semanal.csv')
    assert len(schedule) == 7 * 24 * 3
    assert schedule.w.max() < 3700
    assert schedule.va.max() < 5000
    assert (schedule.va >= schedule.w).all()
    assert schedule.all_requested_served.all()
    for _, group in schedule.groupby('laundry_envelope_w'):
        laundry = group.dropna(subset=['laundry_phase'])
        assert list(laundry.hour) == [9, 10, 11]
        assert list(laundry.laundry_phase) == ['wash', 'dry', 'dry']
        assert not set(laundry.hour).intersection([8, 12, 13, 14, 15, 17, 18, 19])
    assert data['laundry_design']['cycle_energy_is_assumed']
    assert not data['physical_startup_measurement']


def test_moving_weekly_laundry_changes_timing_without_changing_energy():
    times = pd.date_range('2025-06-21 00:30', periods=7 * 24, freq='h', tz=trip.ZONE)
    nodes = pd.DataFrame({'distance_km': [0., 7511.]})
    roof = np.full((2, len(times)), 5.)
    profile = np.full(24, .2)
    result = trip.replay(times, roof, np.zeros_like(roof), nodes, 22.4, 60,
                         weekly=True, target=1e6, service_profile_kw=profile,
                         laundry_start_hour=9)
    assert result['status'] == 'horizonte'
    assert result['totals_kwh_except_drive_h']['service_out'] == pytest.approx(7 * 4.8 + 2.29 / .9)
    pulses = [row for row in result['trace'] if row['demand_services_kw'] > .2 + 1e-8]
    assert [pd.Timestamp(row['date']).hour for row in pulses] == [9, 10, 11]
    assert result['unserved_last_step_kwh'] == 0
    assert abs(result['energy_residual_kwh']) < 1e-8
