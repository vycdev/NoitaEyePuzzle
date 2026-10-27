"""Fixed synthetic feature controls; no new Eye settings or results regrading."""
import collections as co, importlib.util, itertools as it, math, random
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('m4',ROOT/'scripts/idea_marathon_4_20261027.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

def main():
    start=m.clock('Supplemental synthetic controls before generation');r=random.Random(m.SEED+410);result={}
    text,source=m.corpus();q=m.quantity(text);counts=co.Counter(zip(q,q[1:]));tot=co.Counter(q[:-1]);lm=[[math.log((counts[a,b]+1)/(tot[a]+5)) for b in range(5)] for a in range(5)]
    books=[[x for x in range(83) if m.shape(x)==k] for k in range(5)];assignment=[3,1,0,4,2]
    S=[]
    for _ in range(9):
        a=r.randrange(len(q)-130);z=[]
        for c in q[a:a+130]:
            legal=[x for x in books[assignment[c]] if not z or x!=z[-1]];z.append(r.choice(legal))
        S.append(z)
    assert all(all(a!=b for a,b in zip(s,s[1:])) for s in S)
    target=m.shape_score(S,lm)[0];ex=0
    for _ in range(255):
        p=list(range(83));r.shuffle(p);ex+=m.shape_score(m.relabel(S,p),lm)[0]>=target
    result['F1']=dict(positive_score=target,exceedances=ex,draws=255,p=(ex+1)/256,passes=ex==0,source=source,limit='Known shape-class encoder on corpus windows;mechanical score control,not blind recovery or realistic Eye-length key calibration. No resampling on failure.')
    # Perfectly confusable synthetic transitions must beat random relabelings.
    S=[]
    for _ in range(9):
        z=[r.randrange(83)]
        for _ in range(129):z.append(r.choice([x for x in range(83) if m.hamming(z[-1],x)==1]))
        S.append(z)
    target=m.confus(S)[0];ex=0
    for _ in range(255):
        p=list(range(83));r.shuffle(p);ex+=m.confus(m.relabel(S,p))[0]>=target
    assert target==1 and ex==0
    result['P2']=dict(positive_Hamming1_rate=target,exceedances=ex,draws=255,p=(ex+1)/256,passes=True)
    # A known monotone integer carrier has tiny literal gaps and exact replay.
    S=[[(j+i)%83 for j in range(130)] for i in range(9)];target=m.mdl(S)[0];ex=0
    for _ in range(255):
        p=list(range(83));r.shuffle(p);ex+=m.mdl(m.relabel(S,p))[0]<=target
    assert ex==0
    result['I2']=dict(positive_bits=target,exceedances=ex,draws=255,p=(ex+1)/256,passes=True,exact_roundtrip=all(m.decode_gap(m.encode_gap(s,0),0,len(s))==s for s in S))
    result['scope']=dict(start=start,finish=m.clock('Supplemental synthetic controls complete'),controls_only=True,eye_settings_changed=False,eye_results_regraded=False)
    m.put('SYNTHETIC_CONTROLS.json',result);print(result)

if __name__=='__main__':main()
