from common736 import *
from controls_b736 import call_encoder
import random,math
import sys
def combine(a,b):
    if a==b and a in ('SAT','UNSAT'):return a
    return 'UNKNOWN'
def power_pass(rows):
    return all(sum(x['kind']=='K0' and x['cell']==c and x['status']=='UNSAT' for x in rows)>=4 for c in ['WF11','BG00','RF11'])
def futile(rows):return any(x['kind']=='K0' and x['status'] not in ('UNSAT','NOT_RUN') for x in rows)
def freeze_plan():
    clock('B2_pilot_before');assert read(D/'CONTROLS_B.json')['status']=='PASS'
    assert all(x['done'] for x in read(D/'CONTROL_CHECKLIST.json')['items'])
    blocks=read(G/'pilot_blocks_B.json');lengths=[98,102,117,101,136,123,118,119,113]
    jobs=[]
    for i,b in enumerate(blocks):
        jobs.append({'id':'K0_'+str(i),'kind':'K0','S':b['S'],'trial':b['trial'],'language':b['language']})
        rng=random.Random(736010000+i);streams=[]
        for L in lengths:
            s=[rng.randrange(83)]
            for _ in range(L-1):
                x=rng.randrange(82);s.append(x+int(x>=s[-1]))
            streams.append(s)
        jobs.append({'id':'uniform_'+str(i),'kind':'uniform','S':streams,'seed':736010000+i})
    save(G/'pilot_jobs_B.json',jobs)
    plan={'gap':12,'cells':['WF11','BG00','RF11'],'jobs_sha256':sha(G/'pilot_jobs_B.json'),'blocks':4,'K0_cell_views':12,'uniform_cell_views':12,'inclusive_cap_each_encoder_seconds':45,'required_K0_joint_UNSAT_per_cell':4,'stop':'Require at least90% in EACH cell (4of4 at this sample size). After each complete matched K0+uniform block, stop if even all remaining K0 blocks UNSAT cannot reach90% in any cell. Mark unstarted views NOT_RUN. No B Eye after weakness; no gap extension or continuation.','worker_count':1,'encoders':['cp736.py','cnf736.py'],'source_plan_sha256':sha(D/'CONTROLS_PLAN_B.json'),'frozen_before_first_call_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
    save(D/'POWER_PILOT_PLAN_B.json',plan)
    return plan,jobs
def main(mode='run'):
    if mode=='freeze':
        assert not (D/'POWER_PILOT_PLAN_B.json').exists()
        freeze_plan();clock('B2_pilot_freeze_checkpoint');return
    clock('B2_pilot_run_before')
    plan=read(D/'POWER_PILOT_PLAN_B.json');jobs=read(G/'pilot_jobs_B.json')
    assert sha(G/'pilot_jobs_B.json')==plan['jobs_sha256']
    subprocess.run(['git','cat-file','-e','HEAD:'+str((D/'POWER_PILOT_PLAN_B.json').relative_to(ROOT))],check=True)
    for p,s in read(D/'FROZEN_CONTROLS_B.json')['source_hashes'].items():assert sha(D/p)==s
    results=[]
    for job in jobs:
        for cell in plan['cells']:
            clock('B2_pilot_'+job['id']+'_'+cell)
            q={'S':job['S'],'cell':cell,'A':41,'gap':12}
            enc=[call_encoder(q,'pilot_'+job['id']+'_'+cell,e,45) for e in ['cp','cnf']]
            row={'id':job['id'],'kind':job['kind'],'cell':cell,'status':combine(*[x['status'] for x in enc]),'encoders':enc}
            results.append(row);save(D/'POWER_PILOT_ROWS_B.json',results)
            print(json.dumps({'id':job['id'],'cell':cell,'status':row['status'],'encoder_statuses':[x['status'] for x in enc]}),flush=True)
        if job['kind']=='uniform' and futile(results):
            break
    completed={(r['id'],r['cell']) for r in results}
    for job in jobs:
        for cell in plan['cells']:
            if (job['id'],cell) not in completed:results.append({'id':job['id'],'kind':job['kind'],'cell':cell,'status':'NOT_RUN','encoders':[]})
    save(D/'POWER_PILOT_ROWS_B.json',results)
    k=[x for x in results if x['kind']=='K0'];u=[x for x in results if x['kind']=='uniform']
    passed=power_pass(results)
    bycell={c:{s:sum(x['cell']==c and x['status']==s for x in k) for s in ['SAT','UNSAT','UNKNOWN','NOT_RUN']} for c in plan['cells']}
    summary={'verdict':'POWER_PASS' if passed else 'RELAXATION_WEAK','pilot_pass':passed,'K0':{s:sum(x['status']==s for x in k) for s in ['SAT','UNSAT','UNKNOWN','NOT_RUN']},'uniform':{s:sum(x['status']==s for x in u) for s in ['SAT','UNSAT','UNKNOWN','NOT_RUN']},'K0_by_cell':bycell,'K0_planned':12,'uniform_planned':12,'required_share_each_cell':.9,'seconds':sum(y['process_seconds'] for x in results for y in x['encoders']),'B_Eye_used':False,'excluded_cells':[],'stronger_gap_retry':False,'futility_rule':'At first complete matched block with any failed K0 cell view, its best possible final share is at most3/4, below90%; remaining views not run.'}
    save(D/'POWER_PILOT_B.json',summary)
    if not passed:
        from verdict_b736 import finalizer,render
        result=finalizer({'pilot_pass':False});result.update(summary);save(D/'STAGE_B.json',result);(D/'STAGE_B_TABLE.md').write_text(render(result))
    clock('B2_pilot_checkpoint');print(json.dumps(summary),flush=True)
if __name__=='__main__':main(sys.argv[1] if len(sys.argv)>1 else 'run')
