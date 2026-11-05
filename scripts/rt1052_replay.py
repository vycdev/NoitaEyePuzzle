from rt1052_common import *
from rt1052_run import call,grade
from concurrent.futures import ThreadPoolExecutor
def freeze():
    jobs=[]
    for a in [27,30]:
        for i in range(4):
            ip=L3/f'results/hybrid_naming_1019_20261104/generated/inputs/gate_A{a}_p{i}_plant.json'
            ap=L3/f'results/hybrid_naming_1019_20261104/generated/answers/gate_A{a}_p{i}.json'
            jobs.append(dict(A=a,plant=i,input=pin(ip),answer=pin(ap),search_seed=1052100000+100*(a==30)+i))
    write(R/'REPLAY_FREEZE1052.json',dict(status='FROZEN_BEFORE_REPLAY',jobs=jobs,new_seconds=300,P1_anneal_seconds=60,all_domains=True,shape=OPEN,no_tuning=True,seed_policy='Distinct1052searchseed per plant, shared across arms; original1019source/key seeds are not search inputs. This is a fresh randomized exposed replay, not the original RNG trajectory.',implementation={str(p):sha(p)for p in [ROOT/'scripts/rt1052_anneal.cpp',G/'anneal',ROOT/'scripts/rt1052_run.py',ROOT/'scripts/rt1052_physical.py']},grade='All16outputs sealed before evaluator answers are opened; exact and owner98percent+constructiveequivalence grades separately; first exact legal key only.'))
def run():
    clock('stage2_exposed_start');f=read(R/'REPLAY_FREEZE1052.json')
    assert all(sha(p)==h for p,h in f['implementation'].items())
    jobs=[(j,e)for j in f['jobs']for e in ['new','P1']]
    def work(job):
        j,e=job;p=read(j['input']['path']);assert p['q']==[-1]*83 and p['domains']==[list(range(j['A'])),list(range(j['A'])),[0],[0]]
        p.update(dom=p['domains'],seed=j['search_seed'],cap=300 if e=='new'else 60)
        return call(f'exposed_A{j["A"]}_p{j["plant"]}_{e}',p,e),p
    with ThreadPoolExecutor(max_workers=2)as pool:outputs=list(pool.map(work,jobs))
    write(R/'REPLAY_OUTPUT_SEAL1052.json',dict(outputs=[r[0][0]for r in outputs],before_any_answer_open=True))
    grades=[]
    for (j,e),((result,ww),p)in zip(jobs,outputs):
        ans=read(j['answer']['path']);r=grade(result,ww,p,ans);r.update(A=j['A'],plant=j['plant']);grades.append(r)
    write(R/'REPLAY1052.json',dict(status='COMPLETE',rows=grades,summary={e:dict(exact=sum(r['exact']for r in grades if r['engine']==e),owner=sum(r['owner_pass']for r in grades if r['engine']==e),calls=8,caps=sum(r['summary']['status']=='UNKNOWN'for r in grades if r['engine']==e))for e in ['new','P1']},special_p3=[r for r in grades if r['plant']==3],special_index='p3 means zero-based plant3, as in original gate records',no_tuning=True))
    clock('stage2_exposed_complete')
if __name__=='__main__':freeze()if sys.argv[1]=='freeze'else run()
