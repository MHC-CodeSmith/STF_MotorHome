from pathlib import Path
import sys,json,subprocess,time,threading,collections
base=Path('/home/hipolito/stf-aero-cache');repo=Path('/home/hipolito/stf-aero-review');out=repo/'entregas/comparacao_carrocerias_2026-11-27';python=base/'venv/bin/python'
lock=threading.Lock();failed=threading.Event()
def invoke(script,*args):
 subprocess.run([str(python),str(repo/'scripts'/script),*map(str,args)],cwd=repo,check=True)
def solve_phase(phase,indices):
 pending=collections.deque(indices)
 errors=[]
 def worker(device):
  while True:
   with lock:
    if not pending or failed.is_set():return
   if device==1:
    try:available=json.loads((base/'quality_gpu_availability.json').read_text()).get('gpu1',False)
    except (FileNotFoundError,json.JSONDecodeError):available=False
    if not available:time.sleep(15);continue
   with lock:
    if not pending or failed.is_set():return
    index=pending.popleft()
   try:
    invoke('executar_comparacao_carrocerias.py','--casos',base/phase,'--prefixo',base/'software/openfoam2412','--gpu-lib',base/'software/ogl-install/lib','--workers',1,'--mpi',2,'--devices',device,'--inicio',index,'--fim',index+1,'--potential','--aguardar-malha','--timeout-s',86400)
   except Exception as exc:
    failed.set();errors.append(str(exc));return
  
 threads=[threading.Thread(target=worker,args=(d,)) for d in [0,1]]
 for t in threads:t.start()
 for t in threads:t.join()
 if errors:raise RuntimeError(errors)
solve_phase('precision_v1_quality',range(6))
invoke('coletar_comparacao_carrocerias.py','--casos',base/'precision_v1_quality','--destino',out/'v1')
# Accept the finer original-body case before committing the rest of the fine solves.
solve_phase('precision_v2_quality',[0])
mesh_command=[str(python),str(repo/'scripts/preparar_malhas_campanha.py'),'--casos',str(base/'precision_v2_quality'),'--prefixo',str(base/'software/openfoam2412'),'--workers','2','--inicio','1']
mesh_job=subprocess.Popen(mesh_command,cwd=repo)
try:
 solve_phase('precision_v2_quality',range(1,6))
finally:
 mesh_code=mesh_job.wait()
if mesh_code:raise RuntimeError('Refined mesh preparation failed')
invoke('coletar_comparacao_carrocerias.py','--casos',base/'precision_v2_quality','--destino',out/'v2_refined')
invoke('comparar_refinamentos_cfd.py','--inicial',out/'v1/resumo.json','--refinada',out/'v2_refined/resumo.json','--destino',out)
