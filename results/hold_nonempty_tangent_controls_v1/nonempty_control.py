from __future__ import annotations
import hashlib, importlib.util, itertools, json, random, time
from fractions import Fraction as Q
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
TANGENT=ROOT/'results/hold_cross_length_prices_design_v1/tangent_v1/attempt_03/tangent_control.py'
TANGENT_SHA='c6d18ac3963febc2c8629ce556f91d4d2b4f9d28081eded5905e857fd69fcfc9'
GROUP_SHA='3e8fc4e0eb6ada9699f8dfbea0670f39257cde3a948acb77fc4f47f903684b29'
OLD_SHA='beb119a63e88dc66e9840f1e0de443a3a3295cb0997bb04b92c8a3c7dda817d0'
SEED=2026100611

def load_file(path,name,expected):
    raw=path.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=expected: raise ValueError(f'hash mismatch: {path}')
    spec=importlib.util.spec_from_file_location(name,path); mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod

def evaluate_one(tag,times,tm,gm,old,grid):
    base=gm.evaluate(times,2)['grouped_bound']; exact=old.exact_oracle(times)
    best=base; bestprices=None; tested=0
    for ps in itertools.product(grid,repeat=len(times)-2):
        val,raw,_=tm.priced_bound(times,2,ps,gm); tested+=1
        combined=max(base,val)
        if combined>exact: raise AssertionError({'tag':tag,'times':times,'prices':list(map(str,ps)),'base':base,'tangent':val,'exact':exact,'raw':str(raw)})
        if combined>best: best,bestprices=combined,ps
    return {'tag':tag,'n':len(times),'times':{str(x):sorted(v) for x,v in times.items()},'base':base,'exact':exact,'gap':exact-base,'best_tangent':best,'best_prices':[str(x) for x in bestprices] if bestprices else None,'price_vectors':tested}

def run():
    tm=load_file(TANGENT,'tangent_impl',TANGENT_SHA)
    gm=tm.load(tm.GROUP_PATH,'group_bound',GROUP_SHA); old=tm.load(tm.OLD_PATH,'occupant',OLD_SHA)
    grid=(-Q(1,2),Q(0),Q(1,2)); begun=time.monotonic()
    previous=[
      {'0':{1,6},'1':{9},'2':{3,5,7},'3':{0}},
      {'0':{4,5},'1':{0,2,10},'2':{0},'3':{0}},
    ]
    preliminary=[evaluate_one(f'prior_witness_nonempty_{i}',{int(k):v for k,v in row.items()},tm,gm,old,grid) for i,row in enumerate(previous)]
    rng=random.Random(SEED); sampled=[]; gaps=[]
    for idx in range(100):
        n=4+rng.randrange(3)
        times={x:set(rng.sample(range(12),1+rng.randrange(3))) for x in range(n)}
        base=gm.evaluate(times,2)['grouped_bound']; exact=old.exact_oracle(times)
        row={'index':idx,'n':n,'times':{str(x):sorted(v) for x,v in times.items()},'base':base,'exact':exact,'gap':exact-base}
        sampled.append(row)
        if base<exact:
            gaps.append(row)
            if len(gaps)==6: break
    selected=[]
    for row in gaps:
        times={int(k):set(v) for k,v in row['times'].items()}
        selected.append(evaluate_one(f'seeded_{row["index"]}',times,tm,gm,old,grid))
    elapsed=time.monotonic()-begun
    if elapsed>60: raise TimeoutError(f'60s cap exceeded: {elapsed}')
    return {'status':'PASS_SYNTHETIC','seed':SEED,'max_sampled':100,'sampled_count':len(sampled),'sampled':sampled,'selected_gap_count':len(selected),'selected_gap_results':selected,'prior_witness_nonempty_controls':preliminary,'strict_selected_count':sum(r['best_tangent']>r['base'] for r in selected),'strict_preliminary_count':sum(r['best_tangent']>r['base'] for r in preliminary),'price_grid':['-1/2','0','1/2'],'elapsed_seconds':elapsed}

if __name__=='__main__':
    Path(__file__).with_name('result.json').write_text(json.dumps(run(),indent=2)+'\n',encoding='utf-8')
