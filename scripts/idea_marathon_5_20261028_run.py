"""Sequential own-child controller. All clocks and waiting count toward the same cap."""
from pathlib import Path
import os,json,subprocess,time,datetime as dt
from idea_marathon_5_20261028 import ROOT,OUT,clock,read,put
PYTHON='/Users/vycdev/eyeloop/venv/bin/python'
def run(stage,args,log):
    c=clock(stage+' before');assert c['remaining_s']>2100
    env=os.environ.copy();env.update({'UV_THREADPOOL_SIZE':'1','OMP_NUM_THREADS':'1','OPENBLAS_NUM_THREADS':'1','MKL_NUM_THREADS':'1','VECLIB_MAXIMUM_THREADS':'1','NUMEXPR_NUM_THREADS':'1','TMPDIR':str(OUT/'generated/tmp'),'TMP':str(OUT/'generated/tmp'),'TEMP':str(OUT/'generated/tmp'),'PYTHONPYCACHEPREFIX':str(OUT/'generated/pycache'),'XDG_CACHE_HOME':str(OUT/'generated/cache')})
    with (OUT/'generated'/log).open('w') as f:
        subprocess.run(args,cwd=ROOT,env=env,stdout=f,stderr=subprocess.STDOUT,check=True,timeout=c['remaining_s']-2100)
    print(json.dumps(clock(stage+' checkpoint')),flush=True)
def main():
    # Wait without touching the already-running computation. Never query unrelated processes.
    while not ((OUT/'NULL_i_SUMMARY.json').exists() and (OUT/'generated/NULL_i_CHECKS.json').exists()):
        c=clock('controller waiting for own Stage1 null i');assert c['remaining_s']>2100;time.sleep(30)
    print('Stage1 null i complete; starting sequential controls and remaining batches.',flush=True)
    run('stage1 synthetic sampler and mechanism controls',['node','--v8-pool-size=1','scripts/idea_marathon_5_20261028_controls.cjs'],'controls.log')
    run('stage1 block-preserving null ii',['node','--v8-pool-size=1','scripts/idea_marathon_5_20261028.cjs','null','ii'],'null_ii.log')
    put(OUT/'STAGE1_CHECKPOINT.json',{'utc':dt.datetime.now(dt.timezone.utc).isoformat(),'null_i':read(OUT/'NULL_i_SUMMARY.json')['file'],'null_ii':read(OUT/'NULL_ii_SUMMARY.json')['file'],'count_each':16384,'clock':clock('stage1 all nulls checkpoint')})
    for law in ['cycle83_swap1_100','nonabelian_letter_permutations']:
        run('stage2 '+law,['node','--v8-pool-size=1','scripts/idea_marathon_5_20261028.cjs','plant',law],law+'.log')
    put(OUT/'STAGE2_CHECKPOINT.json',{'utc':dt.datetime.now(dt.timezone.utc).isoformat(),'comparators':{law:read(OUT/f'PLANT_{law}_SUMMARY.json')['file'] for law in ['cycle83_swap1_100','nonabelian_letter_permutations']},'clock':clock('stage2 groupoid comparators checkpoint')})
    run('independent groupoid and physical audit',[PYTHON,'scripts/verify_idea_marathon_5_20261028.py'],'audit.log')
    print('All fixed distributions and independent audit complete; report generation remains.',flush=True)
if __name__=='__main__':
    try:main()
    except Exception as e:
        put(OUT/'CONTROLLER_ERROR.json',{'utc':dt.datetime.now(dt.timezone.utc).isoformat(),'error':str(e),'kind':type(e).__name__,'clock':clock('controller failure checkpoint')});raise
