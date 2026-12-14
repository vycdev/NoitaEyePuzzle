"""One common preparation followed by one disputed replacement, on arbitrary wires."""
from collections import defaultdict,Counter
from time import process_time as cpu
from unittest.mock import patch
import trial,maps,rivals
from inputs import out,save
from near import fwd,rev,change_at
from continuations import canonical,refit
from verify_wire import identity
from solve import timed
from screen640 import data

def group(rows,z,w,method):
    groups=defaultdict(list)
    for rank,variants in enumerate(rows,1):
        for raw,opts in variants:
            tail=bytes(x for j,x in enumerate(raw) if j not in (z,w))
            if method==0:
                known={}
                key=bytes(known.setdefault(x,83+len(known)) if x>=83 else x for x in tail)
                def code(x): return x if x<83 else known.get(x,255)
            else:
                key,eq=identity(tail)
                def code(x): return x+1 if x<83 else -eq.get(x,0)
            l={t:code(y) for t,y in opts[z].items()}
            h={t:code(y) for t,y in opts[w].items()}
            groups[key].append((rank,raw,opts,l,h))
    return groups

def test(p,moves,pair,holes,method):
    rows=[(fwd if method==0 else rev)(p,m,holes) for m in moves]
    orig=[t for r in p['crib'] for t in r[30:]]
    freq=Counter(sum(p['crib'],[]))
    allowed=set(freq)-{26}
    counts=Counter()
    records=[]
    for z,w in (holes,holes[::-1]):
        cls=group(rows,z,w,method)
        for group_rows in cls.values():
            if not set(pair)<={r[0] for r in group_rows}: continue
            for u in sorted(allowed-{orig[z]}):
                # Code each read by the fixed part. x==y resolves the case
                # where neither appeared among the 52 undisputed reads.
                clean=defaultdict(int)
                sample={}
                for rank,raw,opts,l,h in group_rows:
                    x=opts[z][u]
                    y=raw[w]
                    tag=(l[u],h[orig[w]],x==y)
                    clean[tag]|=1<<(rank-1)
                    sample[tag]=(raw,x)
                after=defaultdict(int)
                for rank,raw,opts,l,h in group_rows:
                    x=opts[z][u]
                    for v,y in opts[w].items():
                        if v==orig[w] or (v==orig[z] and freq[v]==1): continue
                        tag=(l[u],h[v],x==y)
                        if tag in clean: after[tag,v]|=1<<(rank-1)
                for (tag,v),right in after.items():
                    left=clean[tag]
                    cross=left.bit_count()*right.bit_count()-(left&right).bit_count()
                    if not cross: continue
                    counts['cross']+=cross
                    label='clean_tie' if left.bit_count()>1 else 'edited_tie' if right.bit_count()>1 else 'wrong'
                    counts[label]+=1
                    raw,x=sample[tag]
                    sig=canonical(raw[:z]+bytes([x])+raw[z+1:])
                    records.append((z,u,w,v,left,right,sig))
    return counts,sorted(records)

def main():
    start=cpu()
    groups=trial.read(out/'prepare.json')['rows']
    checks={}
    for i,ls in groups.items():
        p,r=data()[int(i)-1]
        for j,k,ms in ls:
            for z in ms:
                if len(z)!=2: continue
                (a,x),t=timed(test,p,r['offers'],[j,k],z,0)
                (b,y),u=timed(test,p,r['offers'],[j,k],z,1)
                assert a==b and x==y
                if i=='7': assert a['cross']==1682
                print(i,a,len(x),t,u,flush=True)
                examples={}
                hist=Counter()
                for q,v,w,h,lmask,rmask,sig in x:
                    label='clean_tie' if lmask.bit_count()>1 else 'edited_tie' if rmask.bit_count()>1 else 'wrong'
                    hist[label,q,w,lmask,rmask]+=1
                    if label in examples: continue
                    grid=change_at(p,q,v)
                    f=refit(grid,r,sig,(w//6,30+w%6,h))
                    assert [sum(1<<(s-1) for s in a) for a in f]==[lmask,rmask]
                    examples[label]=dict(common=[q,v],error=[w,h],sig=list(sig),fits=f)
                checks[i]=dict(counts=a,times=[t,u],examples=examples,hist=[[*k,v] for k,v in sorted(hist.items())])
                save('holes.json',dict(cpu=cpu()-start,checks=checks))
    assert cpu()-start<600
if __name__=='__main__':
    with patch.object(maps,'components',rivals.faster()): main()
