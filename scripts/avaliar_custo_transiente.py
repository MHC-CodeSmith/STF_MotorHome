"""Bounded CPU backend/tolerance comparison, preserving production CFD cases."""
import json
import re
import shutil
import subprocess
import time
from pathlib import Path
from executar_openfoam import ambiente
from processo_cfd_monitorado import run

CACHE = Path('/home/hipolito/stf-aero-cache')
OUT = Path(__file__).resolve().parents[1] / 'entregas/comparacao_carrocerias_2026-11-27/custo_transiente_2026-11-29'
ROOT = CACHE / 'physical_cost_probe_20261129'

def records(path):
    result=[]
    for block in re.split(r'^Time = ', path.read_text(errors='replace'), flags=re.M)[1:]:
        clock=re.search(r'ClockTime = (\S+) s',block)
        cd=re.search(r'^\s*Cd:\s+(\S+)',block,re.M)
        if clock and cd:
            result.append(dict(t=float(block.splitlines()[0]), clock=float(clock[1]), cd=float(cd[1])))
    return result

def main():
    ROOT.mkdir(exist_ok=False)
    OUT.mkdir(parents=True,exist_ok=False)
    env=ambiente(CACHE/'software/openfoam2412')
    env['OMPI_MCA_hwloc_base_binding_policy']='none'
    report={'purpose':'bounded backend and linear tolerance sensitivity; not convergence or validation',
            'checkpoint_s':0.1,'end_s':0.102,'mpi':2,'shared_host_load':True,
            'production_settings_changed':False,'results':[]}
    for source in sorted((CACHE/'modified_physical_time_20261129').glob('02_modificado_*')):
        for mode in ['cpu_reference','cpu_economy']:
            case=ROOT/(source.name+'_'+mode)
            case.mkdir()
            shutil.copytree(source/'system',case/'system')
            (case/'constant').symlink_to(source/'constant',target_is_directory=True)
            for processor in sorted(source.glob('processor[0-9]*')):
                target=case/processor.name
                target.mkdir()
                (target/'constant').symlink_to(processor/'constant',target_is_directory=True)
                shutil.copytree(processor/'0.1',target/'0.1')
            solution=(source/'system/fvSolution').read_text()
            tolerance,relative=('1e-09','0.001') if mode=='cpu_reference' else ('1e-7','0.01')
            solution=re.sub(r' "\(U\|k\|omega\)(Final)?" \{[^\n]+',lambda m:' "(U|k|omega)'+(m[1] or '')+'" {solver smoothSolver; smoother symGaussSeidel; tolerance '+tolerance+'; relTol '+relative+'; maxIter 1000;}',solution)
            if mode=='cpu_economy':
                solution=solution.replace('tolerance 1e-8; relTol .01','tolerance 1e-6; relTol .05')
            (case/'system/fvSolution').write_text(solution)
            control=(source/'system/controlDict').read_text()
            control=re.sub(r'startTime\s+0;', 'startTime .1;',control,count=1)
            control=re.sub(r'endTime\s+2.7;', 'endTime .102;',control,count=1)
            control=control.replace('libs ("libOGL.so");','')
            (case/'system/controlDict').write_text(control)
            case_env=env.copy()
            (case/'.mpi-tmp').mkdir()
            case_env['OMPI_MCA_orte_tmpdir_base']=str(case/'.mpi-tmp')
            start=time.time()
            answer=run(['mpirun','-np','2','pimpleFoam','-case',str(case),'-parallel'],case_env,case/'log.pimpleFoam',1200,guard=True,guard_after_time=.01)
            rows=records(case/'log.pimpleFoam')
            original=records(source/'log.pimpleFoam')
            reference=[r for r in original if .1<r['t']<=.102000001]
            comparisons=[]
            for row in rows:
                nearest=min(reference,key=lambda r:abs(r['t']-row['t']))
                comparisons.append(abs(row['cd']/nearest['cd']-1))
            text=(case/'log.pimpleFoam').read_text(errors='replace')
            errors=[float(x) for x in re.findall(r'time step continuity errors : sum local = (\S+),',text)]
            result={'case':source.name,'mode':mode,'started_unix':start,'solver':answer,'samples':rows,
                    'gpu_reference_samples':reference,'max_cd_relative_difference_nearest_time':max(comparisons,default=None),
                    'max_local_continuity_diagnostic':max(errors,default=None),
                    'solver_end':bool(re.search(r'^End\s*$',text,re.M)),
                    'timing_interval_cpu_s':rows[-1]['clock']-rows[0]['clock'] if len(rows)>1 else None,
                    'timing_interval_gpu_s':reference[-1]['clock']-reference[0]['clock'] if len(reference)>1 else None,
                    'not_a_time_step_sensitivity_study':True}
            report['results'].append(result)
            (OUT/'comparison.json').write_text(json.dumps(report,indent=2)+'\n')
            print(json.dumps({k:v for k,v in result.items() if k not in ['samples','gpu_reference_samples']}),flush=True)

if __name__=='__main__': main()
