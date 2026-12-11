"""One-bank phase law on supplied natural homophones after fixed-role training."""
from evaluate import *

def hist(t,bank,roles,step):
    a,b=roles
    ix=[i for i,x in enumerate(t) if x in bank]
    assert all((bank.index(t[j])-bank.index(t[i]))%len(bank)==1 for i,j in zip(ix,ix[1:]))
    residue=dict(zip(ix,range(len(ix))))
    direct=Counter()
    for phase in range(len(bank)):
        out=t[:]
        for j,p in enumerate(ix):out[p]=bank[(phase+j*step)%len(bank)]
        assert all(x!=y for x,y in zip(out,out[1:]))
        direct[tuple(counts(out[24:],a,b))]+=1
    # Position-label incidence over possible starts. Count every edge by intersection.
    def active(i,labels):
        if i not in residue:return set(range(len(bank))) if t[i] in labels else set()
        return {(j-residue[i]*step)%len(bank) for j,x in enumerate(bank) if x in labels}
    groups=[{i:active(i,role) for i in range(24,len(t))} for role in roles]
    matrix=[[0,0] for _ in bank]
    for direction in (0,1):
        for i,u in groups[direction].items():
            if not u:continue
            for j in (i+2,i+3,i+4):
                for phase in u&groups[1-direction].get(j,set()):
                    matrix[phase][direction]+=1
    assert Counter(map(tuple,matrix))==direct
    return direct

def calc(t,fit,bank,step):
    roles=[set(fit['roles'][:3]),set(fit['roles'][3:])]
    spectra=[hist(t[i],bank,roles,step) for i in TEST]
    d=sum(f-r for f,r in fit['fr'])
    dist=convolve(spectra)
    n=len(bank)**6
    assert sum(dist.values())==n
    rank=sum(weight for (f,r),weight in dist.items() if f-r>=d)
    calls=total=tail=0
    for fr in product(*spectra):
        weight=prod(h[x] for h,x in zip(spectra,fr))
        total+=weight
        tail+=weight*(sum(f-r for f,r in fr)>=d)
        if passes(fr):calls+=weight
    assert total==n and tail==rank
    return dict(n=n,tail=rank,calls=calls,mean=sum((f-r)*weight for (f,r),weight in dist.items())/n)

def main():
    start=time.monotonic()
    key=load(G/'placements.json')
    rows={}
    score=load(G/'natural_fits.json')
    count=0
    for label,t,(_,fit) in zip(key['index'],load(G/'natural.json'),score):
        tag,cohort,mode,arm=label
        if arm!='natural':continue
        count+=1
        banks=key['witness'][tag][cohort]['banks']
        a,b=set(fit['roles'][:3]),set(fit['roles'][3:])
        size,c=min((-len(a&set(v))*len(b&set(v)),c) for c,v in banks.items())
        if size==0:continue
        v=banks[c]
        # At least one full bank traversal is invariant to phase and direction.
        assert max(sum(x in v for x in body) for body in t)>=len(v)
        fr=fit['fr']
        ab=[counts(body[24:],a&set(v),b&set(v)) for body in (t[i] for i in TEST)]
        row=dict(letter=c,bank=v,roles=fit['roles'],fr=fr,within=ab,
                 forward=calc(t,fit,v,1),backward=calc(t,fit,v,-1))
        rows['.'.join(label)]=row
        if fit['call']:print(label,row)
    assert count==246
    print(len(rows),time.monotonic()-start)
    for mode in ('reset','stagger'):
        subset=[r for k,r in rows.items() if mode in k]
        print(mode,len(subset),[sum(r[d]['calls']/r[d]['n'] for r in subset) for d in ['forward','backward']])
    (R/'cycles.json').write_text(json.dumps(dict(seconds=time.monotonic()-start,rows=rows),separators=(',',':'))+'\n')
if __name__=='__main__':main()
