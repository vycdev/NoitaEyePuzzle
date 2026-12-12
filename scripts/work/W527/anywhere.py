"""Finite membership and inventory over unmasked continuous windows."""
from main import *

def windows(runs,n):
    for r,row in enumerate(runs,1):
        seq=[]
        begins=[]
        for a,b in row:
            begins.append(len(seq))
            seq.append(a)
            if b:seq.append(b)
        for w,i in enumerate(begins):
            if i+n>len(seq):break
            if i+n<len(seq) and seq[i+n]<0:continue
            yield r,w,seq[i:i+n]

def inventory(x):
    return len(set(x))

def audit(runs,bodies,n):
    train=Counter()
    full=defaultdict(list)
    totals=Counter()
    for label,b in bodies.items():
        for i in range(len(b)-n+1):
            t=b[i:i+n]
            if n>34 and len(b)!=n:continue
            s=pattern(t)
            k=2*n//3
            f=sum(x in s[:k] for x in s[k:])
            totals['target']+=1
            if f>=4:totals['four_opportunities']+=1
            train[s[:k]]+=1
            full[s].append([label,i])
    if n>34:
        assert len(full)==1
        limit=len(set(next(iter(full))))
        totals['body_inventory']=limit
    matches=[]
    hist=Counter()
    for r,w,t in windows(runs,n):
        s=pattern(t)
        count=inventory(t)
        hist[count]+=1
        totals['source']+=1
        nodouble=all(x!=y for x,y in zip(t,t[1:]))
        totals['no_double']+=nodouble
        totals['fits_83']+=count<=83
        if n>34:
            totals['equal_inventory']+=count==limit
            totals['equal_and_clean']+=count==limit and nodouble
        totals['training']+=train[s[:k]]
        f=forecasts(t)
        totals['qualified_source']+=bool(f)
        if s in full:
            totals['full']+=len(full[s])
            totals['qualified_full']+=len(full[s])*bool(f)
            matches.append([r,w,f,full[s]])
    return dict(counts=totals,inventory=[min(hist),max(hist)],matches=matches)

if __name__=='__main__':
    start=time.monotonic()
    runs=source()
    bodies,_=screen.inputs()
    ids={}
    runs=[[(ids.setdefault(a,len(ids)+1),b) for a,b in row] for row in runs]
    res={}
    for n in list(range(25,35))+list(map(len,bodies.values())):
        res[n]=audit(runs,bodies,n)
        print(n,res[n]['counts'],res[n]['inventory'],flush=True)
    res['seconds']=time.monotonic()-start
    (out/'anywhere.json').write_text(json.dumps(res,indent=2)+'\n')
