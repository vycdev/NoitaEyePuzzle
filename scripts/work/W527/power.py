"""Shared-index conditional sensitivity on Finnish verse. No Eye fitting."""
from anywhere import windows
from main import *

def index(rows):
    scores={}
    for r,w,t in windows(rows,28):
        # At least two held suffixes from training required.
        if sum(x<0 for x in t[18:])<2:continue
        f=forecasts(t)
        if f:
            s=pattern(t)
            old,count=scores.get(s,(0,0))
            scores[s]=(max(old,f),count+2)
    return scores

def experiments(rows):
    for r,w,t in windows(rows,28):
        if not forecasts(t):continue
        wire=pattern(t)
        # Reconstruct the emitted stream from a whole-word codebook.
        codebook={}
        direct=[]
        for a,b in rows[r-1][w:]:
            name=(a,b)
            code=wire[len(direct):len(direct)+1+bool(b)]
            direct.extend(codebook.setdefault(name,code))
            if len(direct)>=28:break
        assert tuple(direct)==wire
        bad=list(wire)
        j=next(j for j in range(18,28) if t[j]<0 and t[j] in t[:18])
        bad[j]=82
        yield [r,w,all(x!=y for x,y in zip(t,t[1:]))],wire,pattern(bad)

def evaluate(obs,draws):
    total=Counter()
    traces={}
    for sig,z in obs.items():
        tails=[1+sum(null.get(sig,(0,0))>=z for null in arm) for arm in draws]
        passed=min(tails)<=5 and max(tails)<=10
        traces[sig]=[*z,*tails,passed]
    return traces

def run():
    start=time.monotonic()
    ids={}
    rows=[[(ids.setdefault(a,len(ids)+1),b) for a,b in row] for row in source()]
    cases=list(experiments(rows))
    assert len(cases)==338
    obs=index(rows)
    draws=[]
    sparse={}
    for arm in ['suffix','word']:
        draws.append([])
        for c in range(199):
            block=index(draw(rows,arm,c))
            relevant={k:v for k,v in block.items() if k in obs}
            draws[-1].append(relevant)
            if relevant:sparse[f'{arm}_{c}']={bytes(k).hex():v for k,v in relevant.items()}
        print(arm,time.monotonic()-start,flush=True)
    stats=evaluate(obs,draws)
    miss=[0,0,200,200,False]
    records=[p+[stats[s],stats.get(b,miss)] for p,s,b in cases]
    data=dict(occurrences=len(cases),unique=len(obs),calls=sum(row[3][-1] for row in records),
              clean_calls=sum(row[2] and row[3][-1] for row in records),
              corrupted_calls=sum(row[4][-1] for row in records),
              records=records,sparse=sparse,seconds=time.monotonic()-start)
    print({k:v for k,v in data.items() if k not in ('records','sparse')})
    (out/'power.json').write_text(json.dumps(data,separators=(',',':'))+'\n')
if __name__=='__main__':run()
