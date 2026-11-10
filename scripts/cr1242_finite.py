"""Reduced free-naming exhaustive checks for the new puzzle decoder.

This is an engineering oracle with known packets, never a recovery gate.
Run only while two numerical worker slots are available.
"""
from cr1242_run import *

def objective(plain,table):
    total=0.
    for row in plain:
        for t,z in enumerate(row):
            a=row[t-2] if t>=2 else 27;b=row[t-1] if t else 27
            total+=table[(a*28+b)*27+z]
    return total

if __name__=='__main__':
    checkpoint('reduced_exhaustive_engineering_start')
    rng=random.Random(1242000000800);rows=[]
    for case in range(32):
        p=packet(case%28);table=language('EN');n=2+case%4
        slots=sorted(rng.sample(range(83),n));glyphs=[p['key'][x] for x in slots]
        partial=p['key'].copy()
        for x in slots:partial[x]=-1
        expected=[];trials=0
        for perm in itertools.permutations(glyphs):
            trials+=1;key=p['key'].copy()
            for x,g in zip(slots,perm):key[x]=g
            try:plain=decrypt(p['ct'],key,p['sites'],p['actions'])
            except ValueError:continue
            if not legal(plain,p['classes'],p['actions']):continue
            expected.append((objective(plain,table),key,plain))
        assert expected
        label=f'finite_{case}';inp=GEN/'inputs'/f'{label}.txt';serialize(inp,p['ct'],p,{},cap=30,key=partial)
        seal=runone(dict(label=label,input=str(inp.relative_to(ROOT)),cap=30))
        out=load(GEN/'outputs'/f'{label}.json','reduced finite oracle grading')
        assert out['status']=='SAT' and out['complete_search']
        plain=[[out['class_values'][k] for k in b] for b in p['classes']]
        best=max(v[0] for v in expected)
        assert abs(objective(plain,table)-best)<1e-7
        assert any(key==out['key'] and q==plain for score,key,q in expected)
        rows.append(dict(case=case,packet=case%28,free_names=n,permutations=trials,legal_key_texts=len(expected),maximum_objective_agrees=True,
                         complete_search=out['complete_search'],native_seconds=out['seconds'],nodes=out['nodes']))
    dump('REDUCED_EXHAUSTIVE1242.json',dict(utc=utc(),seed=1242000000800,cases=len(rows),key_text_trials=sum(r['permutations'] for r in rows),rows=rows,gate_credit=0))
    checkpoint('reduced_exhaustive_engineering_complete',cases=len(rows))
