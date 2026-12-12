"""Independent null replay for all planted signatures via previous-distance strings."""
from verify_anywhere import distances,verify
from recheck import *
from collections import defaultdict

def samples(rows,arm,c,desired=None):
    rng=random.Random(int(hashlib.sha256(('W527|%s|%d'%(arm,c)).encode()).hexdigest(),16))
    for r,orig in enumerate(rows,1):
        row=list(orig)
        if arm=='word':rng.shuffle(row)
        if arm=='suffix':
            idx=[i for i,(_,b) in enumerate(row) if b]
            perm=idx.copy()
            rng.shuffle(perm)
            for i,j in zip(idx,perm):row[i]=(row[i][0],orig[j][1])
        seq=[x for u,v in row for x in ([u,'#'+v] if v else [u])]
        prev=distances(seq)
        starts=[i for i,x in enumerate(seq) if x[0]!='#']
        for w,i in enumerate(starts):
            if i+28>len(seq):break
            if i+28<len(seq) and seq[i+28][0]=='#':continue
            if desired is not None:
                # The last eight positions must have exactly the right links into the window.
                if bytes(v if v<=j else 0 for j,v in enumerate(prev[i+20:i+28],20)) not in desired:continue
            t=seq[i:i+28]
            sign={x:j for j,x in enumerate(t)}
            wire=[sign[x] for x in t]
            f=verify(t,wire)
            if f:yield r,w,t,wire,f

def run():
    t0=time.monotonic()
    rows=book()
    original=list(samples(rows,'none',0))
    keyset={}
    obs=defaultdict(list)
    for r,w,t,wire,f in original:
        m=matrix(wire)
        obs[m].append(f)
        labels=list(dict.fromkeys(wire))
        keyset[m]=bytes(labels.index(x) for x in wire).hex()
    tails={distances(wire)[20:] for _,_,_,wire,_ in original}
    matches={}
    numerators={m:[1,1] for m in obs}
    for a,arm in enumerate(['suffix','word']):
        for c in range(199):
            block=defaultdict(list)
            for r,w,t,wire,f in samples(rows,arm,c,tails):
                m=matrix(wire)
                if m in obs:block[m].append(f)
            if block:matches[f'{arm}_{c}']={keyset[m]:[max(v),2*len(v)] for m,v in block.items()}
            for m,v in block.items():
                numerators[m][a]+=(max(v),len(v))>=(max(obs[m]),len(obs[m]))
    receipt=json.loads((out/'power.json').read_text())
    assert matches==receipt['sparse']
    def grade(wire):
        m=matrix(wire)
        if m not in obs:return [0,0,200,200,False]
        x,y=numerators[m]
        return [max(obs[m]),2*len(obs[m]),x,y,(x<=5 and y<=10) or (y<=5 and x<=10)]
    assert len(original)==len(receipt['records'])
    for (r,w,t,wire,f),rec in zip(original,receipt['records']):
        bad=wire.copy()
        bad[next(i for i in range(18,28) if t[i][0]=='#' and t[i] in t[:18])]=50
        assert [r,w,1 not in distances(t),grade(wire),grade(bad)]==rec
    data=dict(seconds=time.monotonic()-t0,checked=len(original),nonempty_draws=len(matches))
    print(data)
    (out/'verify_power.json').write_text(json.dumps(data,indent=2)+'\n')
if __name__=='__main__':run()
