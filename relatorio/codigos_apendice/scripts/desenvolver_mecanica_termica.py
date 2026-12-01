...

ROOT=Path(__file__).resolve().parents[1]
...


def main():
    ...
    c=carregar_configuracao(ROOT);d=c['development']
    p={k:v['value'] for k,v in c['parameters'].items()}
    geometry=json.loads((diretorio_entregas(ROOT)/'integracao/layouts_massas.json').read_text())
    typ=geometry['layouts']['A_fixa']['nominal']; a=d['performance_envelope']
    cases=[]
    for mass,ratio,gear_eta,mu in itertools.product([typ['mass_kg'],4250],a['gear_ratio'],a['gear_efficiency'],a['tyre_friction_mu']):
        x,h=typ['cg_x_m'],typ['cg_z_m'];L=p['wheelbase_m'];g=9.80665
        # Front wheel drive: front load diminishes during acceleration.
        # Solving a=(mu*(mg*(L-x)/L - m*a*h/L)-R)/m gives adhesion cap.
        def forces(v,mass=mass,ratio=ratio,gear_eta=gear_eta,mu=mu,g=g,L=L,x=x,h=h):
            drag=consumo_plano(max(v*3.6,1e-6),mass,p['cd_range'][1],p['area_m2'],p['crr_range'][1],p['rho_range'][1],p['eta_traction_range'][1])
            resistance=drag['aerodinamica_n']+drag['rolamento_n']
            motor=min(a['peak_torque_nm']*ratio*gear_eta/a['wheel_radius_m'],a['peak_motor_w']*gear_eta/max(v,.001))
            acceleration_limit=(mu*g*(L-x)/L-resistance/mass)/(1+mu*h/L)
            acceleration=min((motor-resistance)/mass,acceleration_limit)
            return max(0.,acceleration),motor,resistance
        def rhs(t,y): return [forces(y[0])[0],y[0]]
        def target(t,y): return y[0]-a['speed_limit_kmh']/3.6
        target.terminal=True;target.direction=1
        r=solve_ivp(rhs,[0,a['max_time_s']],[0,0],events=target,rtol=1e-8,atol=1e-9,max_step=.05,dense_output=True)
        t=float(r.t[-1]);times=np.linspace(0,t,201);ys=r.sol(times)
        # Theoretical 0-100 with the factory limiter removed only in the model;
        # the same torque/power envelope is integrated past 90 km/h.
        def target100(t,y): return y[0]-100/3.6
        target100.terminal=True;target100.direction=1
        r100=solve_ivp(rhs,[0,a['max_time_s']],[0,0],events=target100,rtol=1e-8,atol=1e-9,max_step=.05)
        rpm100=100/3.6/a['wheel_radius_m']*ratio*60/(2*np.pi)
        case={'mass_kg':mass,'gear_ratio_assumed':ratio,'gear_eta_assumed':gear_eta,'adhesion_mu_assumed':mu,
              'time_to_90_s':t if len(r.t_events[0]) else None,'distance_to_90_m':float(ys[1,-1]),
              'zero_to_100_status':'NAO_ALCANCAVEL_LIMITADOR90','source':'envelope_de_engenharia_nao_curvaOEM',
              'time_to_100_without_limiter_s':float(r100.t[-1]) if len(r100.t_events[0]) else None,
              'motor_rpm_at_100_kmh':rpm100,'zero_to_100_without_limiter_status':'TEORICO_LIMITADOR_REMOVIDO_SO_NO_MODELO'}
        cases.append(case)
        name=f'{mass:.2f}_{ratio}_{gear_eta}_{mu}'
        ...
    losses=[]
    for motor_eta,gear_eta in itertools.product([.85,.90,.95],a['gear_efficiency']):
        wheels=a['peak_motor_w']*gear_eta
        electric=a['peak_motor_w']/motor_eta
        motor_loss=electric-a['peak_motor_w'];gear_loss=a['peak_motor_w']-wheels
        losses.append({'motor_eta_assumed':motor_eta,'gear_eta_assumed':gear_eta,
                       'motor_mechanical_w':a['peak_motor_w'],'wheel_w':wheels,'electrical_w':electric,
                       'motor_inverter_heat_w':motor_loss,'reducer_heat_w':gear_loss,
                       'energy_residual_w':electric-wheels-motor_loss-gear_loss,
                       'oil_grade':None,'oil_volume_l':None,'fluid_flow_l_min':None})
    ...
    thermal=yaml.safe_load((ROOT/'config/bateria_termica_proposta.yaml').read_text())
    base=thermal['assumed']|thermal['official'];s=d['thermal_sweep'];rows=[]
    # Produto cartesiano genérico: inclui massa, UA, cooler, resistência e entropia.
    # `powers_w` é a potência imposta, não uma chave do modelo.
    rename={'mass_kg':'battery_mass_kg'}
    sweep_keys=[k for k in s if k!='note']
    for combo in itertools.product(*(s[k] for k in sweep_keys)):
        cfg=dict(base);row={};power=None
        for key,value in zip(sweep_keys,combo,strict=True):
            if key=='powers_w':
                power=value;row['power_w']=value
            else:
                cfg[rename.get(key,key)]=value
                row['pack_mass_assumed_kg' if key=='mass_kg' else key]=value
        r=resolver(cfg,power);r.pop('history')
        rows.append({**row,**r})
    ...
