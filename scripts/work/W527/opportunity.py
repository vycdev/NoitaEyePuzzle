"""Source-only controls and existential role tests for the registered target patterns."""
from main import *
from itertools import product

def roles(sig):
    k=len(sig)*2//3
    holds=[i for i in range(k,len(sig)) if sig[i] in sig[:k]]
    classes=sorted(set(sig[i] for i in holds))
    ok=[]
    for bits in product([False,True],repeat=len(classes)):
        tags={z for z,b in zip(classes,bits) if b}
        if sig[0] in tags or any(a in tags and b in tags for a,b in zip(sig,sig[1:])):continue
        if forecasts([-(v+1) if v in tags else v+1 for v in sig]):
            ok.append([i for i,v in enumerate(sig) if v in tags])
    return dict(bound=holds,feasible_tags=ok)

def run():
    t0=time.monotonic()
    _,A=screen.inputs()
    role={a['id']:roles(a['core_signature']) for a in A}
    data=defaultdict(Counter)
    checks=Counter()
    sig=A[2]['core_signature']
    ids={}
    for row in source():
        starts=[]
        x=[]
        for a,b in row:
            starts.append(len(x))
            x.append(ids.setdefault(a,len(ids)+1))
            if b:x.append(b)
        for n in sorted(set(a['length'] for a in A)):
            z=data[n]
            k=n*2//3
            for i in starts:
                if i+n>len(x):break
                if i+n<len(x) and x[i+n]<0:continue
                z['available']+=1
                t=x[i:i+n]
                f=forecasts(t)
                if f:
                    z['qualified']+=1
                    # Injective plant, break one predicted suffix.
                    wire=list(pattern(t))
                    j=next(j for j in range(k,n) if t[j]<0 and t[j] in t[:k])
                    assert len(set(wire))<83 and pattern(wire)==pattern(t)
                    wire[j]=82
                    assert pattern(wire)!=pattern(t)
                    z['broken']+=1
                    if all(a!=b for a,b in zip(t,t[1:])):z['no_doubles']+=1
                if n==28:
                    train=t[9]==t[1] and t[15]==t[2] and t[16]==t[13]
                    held=t[18]==t[11] and t[19]==t[2] and t[21]==t[12] and t[22]==t[5]
                    if train:checks['train_equalities']+=1
                    if held:checks['held_equalities']+=1
                    if train and held:checks['both']+=1
                    if pattern(t[:k])==tuple(sig[:k]):checks['train_exact']+=1
                    if f and held:checks['held_and_source_qualifies']+=1
    receipt=dict(roles=role,source=data,P03=checks,seconds=time.monotonic()-t0)
    print(receipt)
    (out/'opportunity.json').write_text(json.dumps(receipt,indent=2)+'\n')
if __name__=='__main__':run()
