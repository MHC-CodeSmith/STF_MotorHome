"""Read-only live steady diagnostics and automatic local report at solver completion."""
import csv
import json
import os
import re
import subprocess
import time
from pathlib import Path
from cfd_estacionario_prazo import collect, ROOT, OUT


def main():
    env=os.environ.copy();env['XDG_RUNTIME_DIR']='/run/user/1000'
    while True:
        state=json.loads((OUT/'steady_status.json').read_text())
        live={'updated_unix':time.time(),'status':state['status'],'cases':[]}
        for name,job in state.get('jobs',{}).items():
            case=ROOT/name;label=job.get('stage');log=case/('log.'+str(label))
            if not log.exists(): continue
            row=collect(case,label);row['case']=name;live['cases'].append(row)
            with (OUT/(name+'_steady_history.csv')).open('w') as f:
                writer=csv.writer(f);writer.writerow(['stage','iteration','Cd'])
                for stage in ['upwind_stabilisation','high_order']:
                    source=case/('log.'+stage)
                    if not source.exists():continue
                    for block in re.split(r'^Time = ',source.read_text(errors='replace'),flags=re.M)[1:]:
                        cd=re.search(r'^\s*Cd:\s+(\S+)',block,re.M)
                        if cd:writer.writerow([stage,block.splitlines()[0],cd[1]])
        tmp=OUT/'steady_live.tmp';tmp.write_text(json.dumps(live,indent=2)+'\n');tmp.replace(OUT/'steady_live.json')
        active=subprocess.run(['systemctl','--user','is-active','stf-aero-steady-deadline-20261129'],env=env,capture_output=True,text=True).stdout.strip()
        if active not in ['active','activating']:
            # No need to wait for the deadline when the selected steady work has ended.
            if state['status'] not in ['not_needed_physical_candidate_selected','waiting_for_physical_screen']:
                subprocess.run(['/home/hipolito/stf-aero-cache/venv/bin/python',str(Path(__file__).with_name('fechar_cfd_prazo.py'))],env=env,check=True)
            break
        time.sleep(30)

if __name__=='__main__':main()
