"""Bounded documented SIMPLEC fallback; preserve strict final acceptance and provenance."""
import hashlib
import json
import os
import re
import shutil
import subprocess
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from executar_openfoam import ambiente
from processo_cfd_monitorado import run

REPO=Path(__file__).resolve().parents[1]
CACHE=Path('/home/hipolito/stf-aero-cache')
OUT=REPO/'entregas/comparacao_carrocerias_2026-11-27/prazo_8h_2026-11-29'
ROOT=CACHE/'steady_simplec_deadline_20261129'
ENV=ambiente(CACHE/'software/openfoam2412');ENV['XDG_RUNTIME_DIR']='/run/user/1000'
ENV['OMPI_MCA_hwloc_base_binding_policy']='none'
LOCK=threading.Lock()
STATE={'method':'steady SIMPLEC, native CPU, bounded by original eight-hour deadline',
       'physical_validation':False,'grid_independence':False,'jobs':{}}

def save():
    with LOCK:
        STATE['updated_unix']=time.time()
        tmp=OUT/'steady_status.tmp';tmp.write_text(json.dumps(STATE,indent=2)+'\n');tmp.replace(OUT/'steady_status.json')

def collect(case,label):
    text=(case/('log.'+label)).read_text(errors='replace')
    values=[float(v) for v in re.findall(r'^\s*Cd:\s+(\S+)',text,re.M)]
    span=(max(values[-50:])-min(values[-50:]))/abs(sum(values[-50:])/50) if len(values)>=50 else None
    residuals={}
    for field in ['p','Ux','Uy','Uz','k','omega']:
        # First solve per SIMPLE iteration defines the acceptance residual.
        found=[]
        for block in re.split(r'^Time = ',text,flags=re.M)[1:]:
            m=re.search(r'Solving for '+field+r', Initial residual = (\S+),',block)
            if m: found.append(float(m[1]))
        residuals[field]=found[-1] if found else None
    return {'stage':label,'steps':len(values),'last_cd':values[-1] if values else None,
        'mean_cd_last500':sum(values[-500:])/len(values[-500:]) if values else None,
        'cd_range_last50_relative':span,'last_initial_residuals':residuals,
        'solver_converged':'SIMPLE solution converged' in text,
        'accepted':label=='high_order' and 'SIMPLE solution converged' in text and span is not None and span<.01,
        'upwind_stage_not_final_result':label!='high_order'}

def main():
    deadline=json.loads((OUT/'status.json').read_text())['deadline_unix']
    STATE.update(deadline_unix=deadline,status='waiting_for_physical_screen')
    save()
    # Avoid starting another campaign if the transient candidate passes its screens.
    while time.time()<deadline-900:
        current=json.loads((OUT/'status.json').read_text())
        status=current['status']
        if status=='no_candidate_passed_accuracy_and_8h_cost_screens' or status=='error': break
        if status in ['running_budgeted_physical_continuation','finished','stopped_at_budget_or_solver_guard']:
            STATE['status']='not_needed_physical_candidate_selected';save();return
        time.sleep(10)
    if time.time()>=deadline-900:
        STATE['status']='insufficient_budget_for_fallback';save();return
    # This is a fallback after completed/failed screens, never interrupt a selected run.
    subprocess.run(['systemctl','--user','freeze','stf-aero-modified-recovery-20261129'],env=ENV,check=False)
    subprocess.run(['systemctl','--user','stop','stf-aero-physical-time-20261129'],env=ENV,check=False)
    ROOT.mkdir(exist_ok=False)
    STATE['status']='running';save()
    def job(source):
        case=ROOT/source.name;case.mkdir()
        shutil.copytree(source/'system',case/'system')
        (case/'constant').symlink_to(source/'constant',target_is_directory=True)
        for processor in sorted(source.glob('processor[0-9]*')):
            target=case/processor.name;target.mkdir()
            (target/'constant').symlink_to(processor/'constant',target_is_directory=True)
            shutil.copytree(processor/'7700',target/'7700')
        (case/'.mpi-tmp').mkdir()
        env=ENV.copy();env['OMPI_MCA_orte_tmpdir_base']=str(case/'.mpi-tmp')
        # SIMPLEC documented without pressure under-relaxation; transport kept at .7 for stability.
        solution='''FoamFile {version 2.0; format ascii; class dictionary; object fvSolution;}
solvers {
 p {solver GAMG; tolerance 1e-8; relTol .01; smoother GaussSeidel; cacheAgglomeration true; maxIter 1000;}
 "(U|k|omega)" {solver smoothSolver; smoother symGaussSeidel; tolerance 1e-8; relTol .01; maxIter 1000;}
}
SIMPLE {nNonOrthogonalCorrectors 1; consistent yes; residualControl {p 1e-5; U 1e-6; "(k|omega)" 1e-6;}}
relaxationFactors {equations {U .7; k .7; omega .7;}}
'''
        (case/'system/fvSolution').write_text(solution)
        control=(source/'system/controlDict').read_text().replace('libs ("libOGL.so");','')
        schemes=(source/'system/fvSchemes').read_text()
        protocol={'source_case':str(source),'checkpoint_iteration':7700,'source_is_unaccepted_initial_guess':True,
            'geometry_and_mesh_and_BCs_preserved':True,'algorithm':'SIMPLEC without pressure under-relaxation',
            'steady_acceptance':{'p':1e-5,'U_k_omega':1e-6,'last50_Cd_range_over_mean':.01},
            'source_url':'https://www.openfoam.com/documentation/user-guide/6-solving/6.3-solution-and-algorithm-control',
            'not_physical_time':True,'physical_validation':False,'mpi':2,'stages':[]}
        STATE['jobs'][case.name]=protocol;save()
        for label,count,limit in [('upwind_stabilisation',150,3600),('high_order',650,14400)]:
            starts=[]
            for processor in case.glob('processor[0-9]*'):
                starts.append({float(p.name) for p in processor.iterdir() if p.is_dir() and p.name.replace('.','',1).isdigit() and (p/'U').exists()})
            start=max(set.intersection(*starts))
            stagecontrol=re.sub(r'endTime\s+[0-9.eE+-]+;',f'endTime {start+count:g};',control,count=1)
            (case/'system/controlDict').write_text(stagecontrol)
            (case/'system/fvSchemes').write_text(schemes.replace('bounded Gauss linearUpwind grad(U)','bounded Gauss upwind') if label=='upwind_stabilisation' else schemes)
            evidence=case/'stage_inputs'/label;evidence.mkdir(parents=True)
            for name in ['fvSolution','fvSchemes','controlDict']:shutil.copy2(case/'system'/name,evidence/name)
            protocol['stage']=label;save()
            answer=run(['mpirun','-np','2','simpleFoam','-case',str(case),'-parallel'],env,case/('log.'+label),
                       min(limit,max(1,deadline-time.time()-120)),guard=True)
            collected=collect(case,label);collected.update(answer)
            protocol['stages'].append(collected);save()
            if answer['exit_code']!=0:break
        protocol['status']='accepted_iteratively' if protocol['stages'][-1].get('accepted') else 'not_accepted'
        save()
    try:
        with ThreadPoolExecutor(max_workers=2) as pool:
            list(pool.map(job,sorted((CACHE/'modified_recovery_v1_20261129').glob('02_modificado_*'))))
        STATE['status']='finished';save()
    except Exception as exc:
        STATE['status']='error';STATE['error']=repr(exc);save();raise

if __name__=='__main__':main()
