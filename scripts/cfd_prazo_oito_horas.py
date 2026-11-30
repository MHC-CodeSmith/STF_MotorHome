"""Deadline bounded physical CFD: screen Co 5/10 before selecting a cheaper continuation.

Short agreement screens are not physical validation or time-step independence.
All production and reference data remain separate. No target Cd is imposed.
"""
import bisect
import csv
import hashlib
import json
import math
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
from acompanhar_transiente_modificado import mean_interval

CACHE=Path('/home/hipolito/stf-aero-cache')
REPO=Path(__file__).resolve().parents[1]
OUT=REPO/'entregas/comparacao_carrocerias_2026-11-27/prazo_8h_2026-11-29'
ROOT=CACHE/'physical_deadline_8h_v2_20261129'
SOURCE=CACHE/'modified_physical_time_20261129'
LOCK=threading.Lock()
STATE={}
ENV=ambiente(CACHE/'software/openfoam2412')
ENV['OMPI_MCA_hwloc_base_binding_policy']='none'
ENV['XDG_RUNTIME_DIR']='/run/user/1000'

def save():
    with LOCK:
        STATE['updated_unix']=time.time()
        tmp=OUT/'status.tmp'
        tmp.write_text(json.dumps(STATE,indent=2)+'\n')
        tmp.replace(OUT/'status.json')

def rows(case,log='log.pimpleFoam'):
    path=case/log
    text=path.read_text(errors='replace') if path.exists() else ''
    data=[]
    for block in re.split(r'^Time = ',text,flags=re.M)[1:]:
        cd=re.search(r'^\s*Cd:\s+(\S+)',block,re.M)
        clock=re.search(r'ClockTime = (\S+) s',block)
        if cd and clock:
            data.append({'t':float(block.splitlines()[0]),'cd':float(cd[1]),'clock':float(clock[1])})
    return data,text

def compare(a,b):
    if not a or not b or b[0]['t']>a[0]['t'] or b[-1]['t']<a[-1]['t']-1e-8:
        return {'covered':False,'passed':False}
    times=[r['t'] for r in b]
    errors=[]
    for r in a:
        i=min(max(1,bisect.bisect_left(times,r['t'])),len(b)-1)
        x,y=b[i-1],b[i]
        interpolated=x['cd']+(y['cd']-x['cd'])*(r['t']-x['t'])/(y['t']-x['t'])
        errors.append(abs(r['cd']/interpolated-1))
    return {'covered':True,'max_relative_cd_difference':max(errors),
            'passed':all(math.isfinite(x) for x in errors) and max(errors)<.005}

def prepare(source,case,co,end,start='.1'):
    case.mkdir(parents=True,exist_ok=False)
    shutil.copytree(source/'system',case/'system')
    (case/'constant').symlink_to(source/'constant',target_is_directory=True)
    for processor in sorted(source.glob('processor[0-9]*')):
        target=case/processor.name
        target.mkdir()
        (target/'constant').symlink_to(processor/'constant',target_is_directory=True)
        shutil.copytree(processor/str(float(start)),target/str(float(start)))
    solution='''FoamFile {version 2.0; format ascii; class dictionary; object fvSolution;}
solvers {
 p {solver GAMG; tolerance 1e-6; relTol .05; smoother GaussSeidel; cacheAgglomeration true; maxIter 1000;}
 pFinal {$p; relTol 0;}
 "(U|k|omega)" {solver smoothSolver; smoother symGaussSeidel; tolerance 1e-7; relTol .01; maxIter 1000;}
 "(U|k|omega)Final" {solver smoothSolver; smoother symGaussSeidel; tolerance 1e-7; relTol .01; maxIter 1000;}
}
PIMPLE {momentumPredictor yes; nOuterCorrectors 2; nCorrectors 1; nNonOrthogonalCorrectors 1; consistent no; turbOnFinalIterOnly false;}
relaxationFactors {equations {".*" 1;}}
'''
    (case/'system/fvSolution').write_text(solution)
    control=(source/'system/controlDict').read_text()
    changes=[(r'startFrom\s+\w+;','startFrom startTime;'),(r'startTime\s+[0-9.eE+-]+;',f'startTime {start};'),
             (r'endTime\s+[0-9.eE+-]+;',f'endTime {end};'),(r'writeInterval\s+[0-9.eE+-]+;','writeInterval .02;'),
             (r'maxCo\s+[0-9.eE+-]+;',f'maxCo {co};')]
    for pattern,replacement in changes: control=re.sub(pattern,replacement,control,count=1)
    control=control.replace('libs ("libOGL.so");','')
    (case/'system/controlDict').write_text(control)
    (case/'.mpi-tmp').mkdir()
    (case/'protocol.json').write_text(json.dumps({'source':str(source),'checkpoint_s':float(start),
        'physical_time':True,'maxCo':co,'endTime':end,'mpi':2,'backend':'native CPU GAMG/smoothSolver',
        'mesh_changed':False,'geometry_changed':False,'boundary_conditions_changed':False,
        'physical_validation':False,'short_screen_not_time_step_independence':True,
        'input_sha256':{name:hashlib.sha256((case/'system'/name).read_bytes()).hexdigest() for name in ['fvSolution','fvSchemes','controlDict']}},indent=2)+'\n')
    return case

def solve(case,log='log.pimpleFoam',limit=1800):
    env=ENV.copy()
    env['OMPI_MCA_orte_tmpdir_base']=str(case/'.mpi-tmp')
    return run(['mpirun','-np','2','pimpleFoam','-case',str(case),'-parallel'],env,case/log,
               min(limit,max(1,STATE['deadline_unix']-time.time()-60)),guard=True,guard_after_time=.01)

def probe(source):
    result={'case':source.name,'variants':{}}
    for co in [10,5]:
        case=prepare(source,ROOT/f'probe_co{co}'/source.name,co,.12)
        answer=solve(case)
        data,text=rows(case)
        local=[float(v) for v in re.findall(r'time step continuity errors : sum local = (\S+),',text)]
        result['variants'][str(co)]={'path':str(case),'solver':answer,'steps':len(data),
            'end_time':data[-1]['t'] if data else None,'elapsed_s':answer['elapsed_s'],
            'max_local_continuity_diagnostic':max(local,default=None),
            'end_marker':bool(re.search(r'^End\s*$',text,re.M)),
            'finite_cd':bool(data) and all(math.isfinite(r['cd']) for r in data),
            'last_cd':data[-1]['cd'] if data else None}
        with LOCK: STATE['probes'][source.name]=result
        save()
        if answer['exit_code']!=0: break
    return result

def monitor(stop):
    while not stop.wait(20):
        live=[]
        for case in ROOT.glob('production/02_modificado_*'):
            data,text=rows(case)
            if not data: continue
            samples=[(r['t'],r['cd']) for r in data]
            end=data[-1]['t']
            blocks=[mean_interval(samples,.54+i*.54,1.08+i*.54) for i in range(4)] if end>=2.7-1e-8 else []
            drift=(max(blocks)-min(blocks))/abs(sum(blocks)/4) if blocks and all(x is not None for x in blocks) else None
            row={'case':case.name,'physical_time_s':end,'Cd_last':data[-1]['cd'],
                'Cd_time_weighted_after_0_54s':mean_interval(samples,.54,end),
                'block_means':blocks,'block_relative_span':drift,
                'mean_stability_screen_passed':drift is not None and drift<.01,
                'statistical_window_complete':end>=2.7-1e-8,'physical_validation':False,
                'grid_independence':False,'time_step_independence':False,
                'fatal_error':'FOAM FATAL' in text}
            live.append(row)
            with (OUT/(case.name+'_history.csv')).open('w') as stream:
                writer=csv.writer(stream);writer.writerow(['physical_time_s','Cd'])
                writer.writerows(samples)
        STATE['live']=live
        save()

def main():
    OUT.mkdir(parents=True,exist_ok=True); ROOT.mkdir(exist_ok=False)
    previous=json.loads((OUT/'status.json').read_text())
    started=previous['started_unix']
    STATE.update(started_unix=started,deadline_unix=previous['deadline_unix'],
                 revision='v2 retains non-orthogonal pressure correction; rejected aggressive v1 retained separately',
                 status='screening',probes={},live=[],physical_validation=False,
                 acceptance='Cd agreement <0.5% on short window, finite fields, local continuity diagnostic <1e-6; not final validation',
                 original_fine_service_frozen=True)
    save()
    stop=threading.Event(); thread=threading.Thread(target=monitor,args=(stop,),daemon=True);thread.start()
    try:
        sources=sorted(SOURCE.glob('02_modificado_*'))
        with ThreadPoolExecutor(max_workers=2) as pool: results=list(pool.map(probe,sources))
        # The continuing strict reference must cover the entire short comparison window.
        wait_until=min(time.time()+900,STATE['deadline_unix']-600)
        while time.time()<wait_until and any(not rows(s)[0] or rows(s)[0][-1]['t']<.12 for s in sources): time.sleep(10)
        chosen=None
        comparisons={}
        for co in [10,5]:
            comparisons[str(co)]={}
            passed=True
            for source in sources:
                variant=STATE['probes'][source.name]['variants'].get(str(co),{})
                data,_=rows(Path(variant['path'])) if variant else ([], '')
                reference,_=rows(source)
                screen=compare(data,reference)
                coarse,_=rows(ROOT/'probe_co10'/source.name)
                fine,_=rows(ROOT/'probe_co5'/source.name)
                # compare only the common physical-time coverage; interpolate, never iteration index.
                temporal=compare([r for r in coarse if fine and r['t']>=fine[0]['t']],fine) if coarse and fine else {'passed':False}
                rate=variant.get('elapsed_s',1e9)/.02
                projected=rate*(2.7-.12)
                good=(screen.get('passed',False) and temporal.get('passed',False) and variant.get('end_marker',False)
                      and variant.get('finite_cd',False) and variant.get('solver',{}).get('exit_code')==0
                      and variant.get('max_local_continuity_diagnostic',1)>=0
                      and variant.get('max_local_continuity_diagnostic',1)<1e-6
                      and projected < .90*(STATE['deadline_unix']-time.time()))
                comparisons[str(co)][source.name]={'reference_agreement':screen,'Co10_vs_Co5_short_agreement':temporal,
                    'projected_remaining_s_from_short_probe':projected,'passed_for_budgeted_continuation':good}
                passed=passed and good
            if passed and len(sources)==2: chosen=co;break
        STATE['comparisons']=comparisons;STATE['chosen_maxCo']=chosen
        if chosen is None:
            STATE['status']='no_candidate_passed_accuracy_and_8h_cost_screens'
            # Resume the already prepared steady route; do not leave it silently frozen.
            subprocess.run(['systemctl','--user','thaw','stf-aero-modified-recovery-20261129.service'],env=ENV,check=False)
            STATE['original_fine_service_frozen']=False
            save();return
        # Normal end of each pilot created a full .12 s checkpoint on both ranks.
        production=[]
        for source in sources:
            pilot=ROOT/f'probe_co{chosen}'/source.name
            production.append(prepare(pilot,ROOT/'production'/source.name,chosen,2.7,start='.12'))
        # Preserve reference logs and checkpoints, then release CPU/GPU competition.
        subprocess.run(['systemctl','--user','stop','stf-aero-physical-time-20261129.service'],env=ENV,check=True)
        STATE['status']='running_budgeted_physical_continuation';save()
        with ThreadPoolExecutor(max_workers=2) as pool:
            answers=list(pool.map(lambda c:solve(c,limit=max(1,STATE['deadline_unix']-time.time()-90)),production))
        STATE['production_results']=dict(zip([p.name for p in production],answers))
        STATE['status']='finished' if all(a['exit_code']==0 for a in answers) else 'stopped_at_budget_or_solver_guard'
        # Fine-grid job stays parked for the user's fixed budget; all checkpoints remain.
        stop.wait(21)
        save()
    except Exception as exc:
        STATE['status']='error';STATE['error']=repr(exc)
        subprocess.run(['systemctl','--user','thaw','stf-aero-modified-recovery-20261129.service'],env=ENV,check=False)
        STATE['original_fine_service_frozen']=False
        save();raise
    finally:
        stop.set();thread.join(timeout=30);save()
        summary=['# CFD — prazo de 8 horas','',f"Estado: {STATE['status']}",'',
            'Comparação curta é triagem numérica; não comprova validação física, independência de malha nem de passo de tempo.',
            'Resultados e critérios completos: status.json. Históricos CSV preservam tempo físico e Cd.',
            'O modelo, a malha e as condições de contorno foram preservados. Não houve ajuste para Cd desejado.','']
        (OUT/'RESUMO.md').write_text('\n'.join(summary))

if __name__=='__main__':main()
