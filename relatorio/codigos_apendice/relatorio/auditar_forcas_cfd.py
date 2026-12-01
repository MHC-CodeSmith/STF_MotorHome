...

ROOT = Path(__file__).resolve().parents[1]
CACHE = Path('/home/hipolito/stf-aero-cache')
OUT = ROOT/'relatorio/dados_revisao/cfd_forcas_reintegradas'
WORK = Path('/tmp/tibira_review/cfd_posprocessamento')
...
env = ambiente(CACHE/'software/openfoam2412')


def main():
    ...
    results = {}
    for label in ['02_modificado_a_sem_paineis', '02_modificado_b_com_paineis']:
        src = CACHE/'steady_simplec_deadline_20261129'/label
        case = WORK/label
        ...
        for directory in ['system', 'constant']:
            if not (case/directory).exists():
                shutil.copytree(src/directory, case/directory, ignore=shutil.ignore_patterns('triSurface', 'polyMesh'))
        for processor in ['processor0', 'processor1']:
            dest = case/processor
            ...
            if not (dest/'constant').exists():
                (dest/'constant').symlink_to(src/processor/'constant', target_is_directory=True)
            for t in ['8450', '8500']:
                if not (dest/t).exists():
                    shutil.copytree(src/processor/t, dest/t)
        patches = {'corpo': 'aurora', 'total': 'aurora pv'} if '_b_' in label else {'total': 'aurora'}
        if '_b_' in label:
            patches['paineis'] = 'pv'
        functions = []
        for name, patch in patches.items():
            functions.append(f'''{name} {{ type forceCoeffs; libs ("libforces.so");
                writeControl timeStep; writeInterval 1; log yes;
                patches ({patch}); rho rhoInf; rhoInf 1.1;
                CofR (0 0 0); liftDir (0 0 1); dragDir (-1 0 0); pitchAxis (0 1 0);
                magUInf 22.222222; lRef 5.998; Aref 5.014946338723832;
            }}''')
        control = '''FoamFile {version 2.0; format ascii; class dictionary; object controlDict;}
            application simpleFoam; startFrom latestTime; startTime 0; stopAt endTime;
            endTime 8500; deltaT 1; writeControl timeStep; writeInterval 50;
            writeFormat binary; writePrecision 8; writeCompression off;
            timeFormat general; timePrecision 6; runTimeModifiable false;
            functions {''' + '\n'.join(functions) + '}\n'
        ...
        command = ['mpirun', '-np', '2', 'simpleFoam', '-case', str(case), '-parallel', '-postProcess', '-time', '8450,8500']
        with (OUT/f'{label}.log').open('w') as log:
            subprocess.run(command, env=env, stdout=log, stderr=subprocess.STDOUT, check=True)
        shutil.copyfile(case/'system/controlDict', OUT/f'{label}_controlDict')
        text = (OUT/f'{label}.log').read_text()
        rows = {}
        for time, section in re.findall(r'Time = (\d+)\n(.*?)(?=\nTime = |\nEnd\n)', text, flags=re.S):
            rows[time] = {}
            for name in patches:
                block = section.split(f'forceCoeffs {name} write:')[-1]
                values = re.search(r'\n\s*Cd:\s*(\S+)\s+(\S+)\s+(\S+)\s+(\S+)', block)
                if values:
                    rows[time][name] = dict(zip(['Cd', 'pressure', 'viscous', 'internal'], map(float, values.groups())))
        results[label] = rows
    ...
