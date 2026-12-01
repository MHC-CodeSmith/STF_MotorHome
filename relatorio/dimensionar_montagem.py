"""Fecha retenção, ventilação e acesso do inversor por dimensionamento de projeto.

Não equivale a ensaio de colisão ou homologação do veículo. Fontes e hipóteses
ficam em dados_revisao/fechamento_montagem/entradas.json.
"""
from pathlib import Path
import hashlib
import json
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np
from scipy.optimize import brentq, root

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'relatorio'))
import montagem_cad as cad

OUT = ROOT / 'relatorio/dados_revisao/fechamento_montagem'


def main():
    c = json.loads((OUT / 'entradas.json').read_text())
    f = c['retention']['mass_kg'] * 9.80665 * c['retention']['lateral_g']
    center = np.array(c['retention']['load_resultant_cg_m'])
    anchors = np.array(c['retention']['floor_anchors_m'])
    lengths = np.linalg.norm(anchors-center,axis=1)
    directions = (anchors-center)/lengths[:,None]
    cases=[]
    for model,stiffness in [('equal',np.ones(4)),('inverse_length',1/lengths)]:
        for angle in range(0,360,15):
            force=f*np.array([np.cos(np.deg2rad(angle)),np.sin(np.deg2rad(angle))])
            # A slack leg cannot carry compression. The common stiffness
            # scale cancels in the force split; no fabricated strap E is used.
            def equilibrium(displacement):
                tension=stiffness*np.maximum(0,-directions[:,:2]@displacement)
                return directions[:,:2].T@tension+force
            sol=root(equilibrium,[1.,1.])
            tension=stiffness*np.maximum(0,-directions[:,:2]@sol.x)
            residual=float(np.max(abs(equilibrium(sol.x))))
            assert residual<1e-5
            cases.append({'angle_deg':angle,'stiffness_model':model,
                          'tensions_n':tension.tolist(),'force_residual_n':residual,
                          'floor_normal_reaction_n':84*9.80665-float(directions[:,2]@tension)})
    maximum=max(max(case['tensions_n']) for case in cases)
    capacity=c['retention']['lashing_capacity_n']
    anchor_capacity=c['retention']['anchor_capacity_n']
    retention={'design_force_n':f,'maximum_leg_tension_n':maximum,
               'lashing_capacity_n':capacity,'anchor_design_capacity_n':anchor_capacity,
               'anchor_commercial_capacity_n':c['retention']['commercial_system_rating_n'],
               'lashing_utilization':maximum/capacity,'anchor_utilization':maximum/anchor_capacity,
               'cases':cases,'anchors_m':anchors.tolist(),'load_resultant_cg_m':center.tolist(),
               'friction_credited':False,'unverified_original_rings_relied_on':False,
               'body_attachment_physically_tested':False,'anchor_model':c['retention']['anchor_model']}
    assert maximum<min(capacity,anchor_capacity)
    width,length,thick=c['retention']['backing_plate_m']
    plate_stress=1.5*anchor_capacity*.025/(width*thick**2/6)
    shear_capacity_each_bolt=.6*800e6*36.6e-6/1.25
    tensile_capacity=.9*800e6*36.6e-6/1.25
    # Upper bound: full8kN counted in both horizontal shear and normal force.
    shear=anchor_capacity/2
    tension_bolt=anchor_capacity/2+anchor_capacity*.025/.06
    interaction=shear/shear_capacity_each_bolt+tension_bolt/(1.4*tensile_capacity)
    retention.update(backing_plate_design_stress_pa=plate_stress,
                     backing_plate_yield_utilization=plate_stress/235e6,
                     reinforcement_mass_kg=4*width*length*thick*7850,
                     bolt_combined_utilization=interaction)
    assert plate_stress<235e6 and interaction<1
    # Parallel fans: flows add at the same pressure, not static pressures.
    fan = c['ventilation']
    heat_w=4000*(1/.9-1)+18+fan['budget_power_w']
    q_required=heat_w/(1.1*1005*10)*3600
    flows = np.array(fan['curve_cfm']) * 1.69901082
    pressure = np.array(fan['curve_pa'])
    def system(q):
        velocity = (q / 3600) / (np.pi * fan['duct_diameter_m'] ** 2 / 4)
        reynolds = 1.1 * velocity * fan['duct_diameter_m'] / 1.85e-5
        friction=64/max(reynolds,1) if reynolds<2300 else .3164/reynolds**.25
        return (friction * fan['total_duct_length_m'] / fan['duct_diameter_m']
                + fan['sum_local_k']) * 1.1 * velocity ** 2 / 2 + fan['filter_allowance_pa']*(q/q_required)**2
    def fan_pressure(q, voltage):
        ratio = voltage / 48  # Conservative affinity-law voltage/speed approximation.
        return max(0, float(np.interp(q / (2 * ratio), flows,
                   np.maximum(0, pressure - fan['curve_reading_margin_pa'])))) * ratio ** 2*(1.1/fan['fan_curve_reference_density_kg_m3'])
    points = []
    for voltage in [43.5, 48]:
        q = brentq(lambda q: fan_pressure(q, voltage) - system(q), 1, 2 * flows[-1] * voltage / 48)
        points.append({'voltage_v': voltage, 'flow_m3_h': q, 'pressure_pa': system(q),
                       'air_temperature_rise_k': heat_w / (1.1 * 1005 * q / 3600)})
        assert q > q_required
    # All auxiliaries fit the already assumed 0.6 kWh/day LV allocation.
    # Fans are supplied by the 48 V bank; the other loads retain the canonical LV conversion.
    eta_lv=c['energy_allocation_kwh_day']['low_voltage_efficiency']
    resolved=json.loads((ROOT/'entregas/integrado_maxeon1560_cfd_modificado/parametros_resolvidos.json').read_text())
    assert eta_lv==resolved['parameters']['eta_lv']['value']
    budget = fan['budget_power_w'] * 24 / 1000 + (.04 + .025 + .15) / eta_lv
    assert budget <= .6 / eta_lv
    ventilation = {'model': '2 x ebm-papst 4418 N, parallel',
                   'heat_including_fan_allowance_w':heat_w,'required_flow_m3_h': q_required, 'system_pressure_at_requirement_pa': system(q_required),
                   'operating_points': points, 'nominal_fan_power_w': 10.8,
                   'budget_fan_power_w': fan['budget_power_w'],
                   'bank_dc_daily_budget_kwh': budget, 'existing_dc_allowance_at_bank_kwh': .6 / eta_lv,
                   'extra_energy_added_to_previous_mean_kwh': 0,
                   'curve_is_approximate_digitization': True}
    # Verify the original layout mesh and the revised service envelope.
    source = ROOT / 'entregas/integrado_maxeon1560/integracao/A_fixa.glb'
    parts = []
    for name, vertices, faces, _ in cad.ler(source, cad.CARGA):
        vertices = vertices.copy()
        if 'US5000' in name:
            vertices += [cad.AVANCO_BANCO_A, 0, cad.SUBIDA_BANCO]
        if name.endswith('cooktop_armazenado'):
            vertices += [-cad.RECUO_COOKTOP, 0, 0]
        parts.append((name, vertices, faces))
    contacts=[]
    for anchor in anchors:
        lower=np.minimum(center,anchor)-.020
        upper=np.maximum(center,anchor)+.020
        for name,vertices,_ in parts:
            if 'portatil' in name or 'piso' in name: continue
            if (np.minimum(upper,vertices.max(0))-np.maximum(lower,vertices.min(0))>1e-6).all():
                contacts.append(name)
    assert not contacts,contacts
    retention['other_equipment_in_lashing_envelopes']=contacts
    inv = next(item for item in parts if item[0].endswith('_inversor'))
    def collisions(dz):
        lo, hi = inv[1].min(0) + [0, 0, dz] - .1, inv[1].max(0) + [0, 0, dz] + .1
        return [name for name, v, _ in parts if name != inv[0]
                and (np.minimum(hi, v.max(0)) - np.maximum(lo, v.min(0)) > 1e-6).all()]
    delta = c['inverter']['vertical_translation_m']
    before, after = collisions(0), collisions(delta)
    assert len(before) == 1 and not after
    beam_bottom = next(v.min(0)[2] for name, v, _ in parts if name == before[0])
    top = inv[1].max(0)[2] + delta
    assembly = {'inverter_translation_z_m': delta, 'service_clearance_m': .1,
                'body_to_beam_after_m': beam_bottom - top,
                'extra_clearance_after_m': beam_bottom - top - .1,
                'service_envelope_collisions_before': before,
                'service_envelope_collisions_after': after,
                'mass_change_kg': 0, 'vehicle_cg_z_change_m': 31 * delta / 4042.78262976,
                'source_layout_sha256': hashlib.sha256(source.read_bytes()).hexdigest()}
    import trimesh
    scene = trimesh.Scene()
    for name, v, faces in parts:
        if name == inv[0]: v = v + [0, 0, delta]
        scene.add_geometry(trimesh.Trimesh(vertices=v, faces=faces, process=False), node_name=name)
    scene.export(OUT / 'layoutA_acesso_corrigido.glb')
    result = {'retention': retention, 'ventilation': ventilation, 'assembly': assembly,
              'design_checks_passed': True, 'physical_tests_performed': False,
              'inputs_sha256': hashlib.sha256((OUT / 'entradas.json').read_bytes()).hexdigest()}
    (OUT / 'resultados.json').write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n')
    def fmt(value,digits=1): return f'{value:.{digits}f}'.replace('.',',')
    vals={'VentRequisito':q_required,'VentPerdaReq':system(q_required),
          'VentBaixaTensao':points[0]['flow_m3_h'],'VentNominal':points[1]['flow_m3_h'],
          'VentAquecimento':points[0]['air_temperature_rise_k'],'VentCalor':heat_w}
    (ROOT/'relatorio/valores_montagem.tex').write_text('% Gerado por dimensionar_montagem.py\n'+
        ''.join('\\newcommand{\\'+key+'}{'+fmt(value)+'}\n' for key,value in vals.items()))

    fig, axes = plt.subplots(1, 2, figsize=(10, 3.7), layout='constrained')
    q = np.linspace(1, 300, 300)
    axes[0].plot(q, [system(x) for x in q], label='Dutos, grelhas e filtro')
    for voltage in [43.5, 48]:
        axes[0].plot(q, [fan_pressure(x, voltage) for x in q], label=f'2 ventiladores, {voltage:g} V')
    axes[0].axvline(q_required, color='gray', ls=':', label='Vazão térmica mínima')
    axes[0].set(xlabel='Vazão total [m³/h]', ylabel='Pressão [Pa]', ylim=(0, 100))
    axes[0].legend(fontsize=8);axes[0].grid(alpha=.2)
    ax = axes[1]
    for x, top_inv, title in [(0, 1.525, 'Antes'), (.6, top, 'Adotado')]:
        ax.add_patch(Rectangle((x, top_inv - .565), .323, .565, color='#3979a0', alpha=.7))
        ax.add_patch(Rectangle((x - .02, top_inv), .363, .1, fill=False, ls='--', edgecolor='#cf8c23'))
        ax.add_patch(Rectangle((x - .04, beam_bottom), .403, .05, color='#777777'))
        ax.text(x + .16, 1.76, title, ha='center')
        ax.text(x + .16, 1.15, 'inversor', ha='center', color='white')
    ax.text(.75, 1.69, '110 mm até a viga', ha='center', fontsize=9)
    ax.set(xlim=(-.1, 1.02), ylim=(.9, 1.85), ylabel='Cota vertical global [m]', xticks=[])
    ax.set_title('Rebaixamento de 25 mm; acesso de 100 mm livre')
    fig.savefig(ROOT / 'relatorio/figuras/fechamento_montagem.png', dpi=190)
    plt.close(fig)
    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__':
    main()
