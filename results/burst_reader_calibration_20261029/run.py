"""One controller, one serial child worker; stage transitions follow frozen gate."""
from common import *
import subprocess

def worker(stage,n,ns):
    clock(stage+' before worker')
    log=GEN/(stage+'_worker.log')
    with log.open('x') as f:
        subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/'worker.cjs'),stage,str(n),str(ns)],stdout=f,stderr=subprocess.STDOUT,env=os.environ,check=True,cwd=ROOT)
    clock(stage+' worker checkpoint')

def main():
    import finalize,report
    clock('1 before serial execution')
    try:
        os.nice(10);priority={'requested_nice_increment':10,'result':'PASS','nice':os.getpriority(os.PRIO_PROCESS,0)}
    except (PermissionError,OSError) as e:priority={'requested_nice_increment':10,'result':'DENIED','error':str(e),'action':'Inherited priority retained; no escalation or other-process change.'}
    save('PRIORITY.json',priority)
    worker('rehearsal',2,338000000);finalize.close('rehearsal');finalize.rehearse()
    clock('2 before pilot')
    worker('pilot',32,338100000);finalize.close('pilot');pilot=finalize.finalize('pilot')
    save('PILOT_GATE.json',{'power':pilot['power'],'passed':pilot['power_pass'],'rule':'AUC>=.75 in S1 or S2, else mandatory stop TOO_WEAK'})
    clock('2 pilot checkpoint')
    if not pilot['power_pass']:
        save('VERDICT.json',{'verdict':'TOO_WEAK','reason':'Predeclared32-group power gate failed for both scores; sealed main not generated.','main_groups_per_reader':0})
    else:
        elapsed=clock('3 before main')['charged_seconds'];forecast=read('PILOT_WORKER.json')['seconds']*8+300
        if elapsed+forecast>=12000:raise RuntimeError('Time limit: fixed256-group main cannot finish with reserved closeout; no smaller replacement.')
        save('MAIN_LAUNCH.json',{'forecast_seconds':forecast,'pilot_worker_seconds':read('PILOT_WORKER.json')['seconds'],'remaining_at_launch':12600-elapsed,'namespace':338200000,'groups_per_reader':256})
        worker('main',256,338200000);finalize.close('main');main=finalize.finalize('main')
        save('VERDICT.json',main['decision']);clock('3 main checkpoint')
    # Seed replay a fixed first8 replicas through the real worker. It cannot
    # influence any fit, power decision or model selection.
    clock('4 before replay')
    stage='main' if (OUT/'MAIN_CLOSED_SEAL.json').exists() else 'pilot';ns=338200000 if stage=='main' else 338100000
    worker('replay',8,ns)
    expected=(GEN/(stage+'.jsonl')).read_bytes().splitlines(keepends=True)[:64]
    got=(GEN/'replay.jsonl').read_bytes().splitlines(keepends=True)
    assert expected==got
    save('REPLAY.json',{'status':'PASS','stage':stage,'matched_replicates':8,'rows':64,'byte_identical':True,'raw_replay':pin(GEN/'replay.jsonl')})
    clock('4 verdict and verification checkpoint');report.main()

if __name__=='__main__':main()
