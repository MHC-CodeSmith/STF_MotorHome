...

ROOT = Path(__file__).resolve().parents[1]
E = ROOT/'entregas/integrado_maxeon1560_cfd_modificado'


def main():
    ...
    parser.add_argument('--retomar', action='store_true', help='Preserva três modelos já concluídos; repete energia e continua missão')
    ...
    env = os.environ.copy()
    env.update(MOTORHOME_SCENARIO='maxeon1560_cfd_modificado_20261130',
               PYTHONPATH=str(ROOT/'src'), OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1')
    digest = hashlib.sha256((ROOT/'config/parametros_globais.yaml').read_bytes()).hexdigest()
    logs = E/'logs_referencia_unica'
    ...
    receipt = {'config_sha256': digest, 'started_utc': datetime.now(timezone.utc).isoformat(),
               'invariant_source': 'entregas/integrado_maxeon1560', 'commands': [], 'complete': False}

    def run(name, *args):
        if hashlib.sha256((ROOT/'config/parametros_globais.yaml').read_bytes()).hexdigest() != digest:
            raise RuntimeError('Configuração alterada durante execução')
        cmd = [sys.executable, str(ROOT/f'scripts/{name}.py'), *args]
        with (logs/f'{name}.log').open('w') as stream:
            r = subprocess.run(cmd, check=False, cwd=ROOT, env=env, stdout=stream, stderr=subprocess.STDOUT)
        item = {'command': cmd, 'returncode': r.returncode, 'log': str((logs/f'{name}.log').relative_to(ROOT))}
        ...
        if r.returncode:
            raise RuntimeError(f'Falhou {name}: {r.returncode}')
        return item

    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        steps = ['desenvolver_mecanica_termica', 'integrar_freios_massa', 'desenvolver_energia_sistemas', 'desenvolver_despacho_i25']
        if args.retomar:
            for step in [s for s in steps if s != 'desenvolver_energia_sistemas']:
                receipt['commands'].append({'command': [sys.executable, f'scripts/{step}.py'], 'returncode': 0,
                    'log': str((logs/f'{step}.log').relative_to(ROOT)), 'preserved_previous_success': True})
            steps = ['desenvolver_energia_sistemas']
        futures = [pool.submit(run, step) for step in steps]
        for f in concurrent.futures.as_completed(futures):
            receipt['commands'].append(f.result())
            ...
    receipt['commands'].append(run('fechar_i29_velocidade', '--workers', '4'))
    receipt['commands'].append(run('fechar_i29_velocidade', '--figura'))
    receipt['commands'].append(run('sensibilizar_cenario_integrado'))
    receipt['complete'] = True
    receipt['finished_utc'] = datetime.now(timezone.utc).isoformat()
    ...
