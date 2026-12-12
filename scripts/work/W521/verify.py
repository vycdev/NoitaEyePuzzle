"""Independent seeded count replay and numerical checks."""
import hashlib, math, random, json, statistics, time
from collections import Counter, defaultdict
from itertools import accumulate
from fractions import Fraction
from screen import OUT, L, ARMS
from bounds import parse

def replay(lang,runs,arm):
    start=time.monotonic()
    record=json.loads((OUT/(lang+'-'+arm+'.json')).read_text())
    bank=defaultdict(list)
    heads=[]
    for j,s in enumerate(runs):
        for p,c in enumerate(s):
            if p+136<=len(s): heads.append(c)
            if p+98<=len(s): bank[c].append((j,p))
    low,rem=divmod(83,len(bank))
    rare=sorted(bank,key=lambda c:len(bank[c]))
    source=possible=covered=checks=0
    full=[]
    for i in range(record['tally']['proposals']):
        rng=random.Random(int(hashlib.sha256(('W521|%s-%s|%d'%(lang,arm,i)).encode()).hexdigest(),16))
        head=heads[rng.randrange(len(heads))]
        bodies=[]
        while len(bodies)<len(L):
            j,p=bank[head][rng.randrange(len(bank[head]))]
            n=L[len(bodies)]
            block=runs[j][p:p+n]
            if len(block)==n: bodies.append(block)
        text=''.join(bodies)
        complete=all(c in text for c in rare)
        source+=complete
        if not complete and i>=512: continue
        order=sorted(bank)
        rng.shuffle(order)
        sizes={c:low+int(order.index(c)<rem) for c in bank}
        viable=all(text.count(c)>=sizes[c] for c in rare)
        possible+=viable
        if not viable and i>=512: continue
        # Alias names are immaterial. Advance the label permutation, then
        # generate ranks by cumulative weights or independent cycling.
        labels=list(range(82))
        rng.shuffle(labels)
        seen={(head,0)}
        counts=[]
        for s in bodies:
            last=(head,0)
            count=0
            next_index=Counter({head:1})
            for c in s[1:]:
                k=sizes[c]
                if arm=='rotate':
                    rank=next_index[c]%k
                    next_index[c]+=1
                else:
                    weights=[9*(k-1) if arm=='prefer' else 1]+[1]*(k-1)
                    if last[0]==c: weights[last[1]]=0
                    ticket=rng.randint(1,sum(weights))
                    rank=next(j for j,p in enumerate(accumulate(weights)) if p>=ticket)
                assert last!=(c,rank)
                last=(c,rank)
                seen.add(last)
                count+=last==(head,0)
            counts.append(count)
        checks+=1
        obs=[head,sizes[head],[s.count(head)-1 for s in bodies],counts]
        if i<512: assert obs==record['free'][i]
        if len(seen)==83: full.append(obs)
    assert record['tally']==dict(source_complete=source,multiplicity_ok=possible,proposals=i+1,audits=checks)
    assert record['full']==full and record['accepted']==len(full)
    return dict(replayed=i+1,source=source,possible=possible,checks=checks,accepted=len(full),seconds=time.monotonic()-start)

def check_class(lang):
    report=json.loads((OUT/'summary.json').read_text())
    def vec(obs):
        x=[Fraction(c,n-1) for c,n in zip(obs,L)]
        v=sum(y*y for y in x)/9-(sum(x)/9)**2
        return sum(obs),float(v)
    def close(a,b):
        if isinstance(a,(list,tuple)):
            assert len(a)==len(b)
            for x,y in zip(a,b): close(x,y)
        else: assert math.isclose(a,b,abs_tol=1e-12,rel_tol=1e-12)
    target=vec(report['counts'])
    close(target,report['features'])
    data=[[vec(r[-1]) for r in json.loads((OUT/(lang+'-'+a+'.json')).read_text())['free']] for a in ARMS]
    centers=[list(map(statistics.mean,zip(*d[:256]))) for d in data[:2]]
    scales=list(map(statistics.pstdev,zip(*(data[0][:256]+data[1][:256]))))
    def dist(x):
        return [math.hypot(*[(a-b)/s for a,b,s in zip(x,c,scales)]) for c in centers]
    own=[]
    votes=[]
    for i,rows in enumerate(data):
        ds=list(map(dist,rows[256:]))
        votes.append(sum(x<=y for x,y in ds))
        if i<2: own.append([sorted(d[i] for d in ds)[j] for j in (243,253)])
    vals=dict(eye=dist(target),radii=own,rotate_votes=votes,means=centers,sd=scales)
    for k,v in vals.items(): close(v,report[lang]['free'][k])
    return vals

if __name__=='__main__':
    out={}
    for lang in ('EN','FI'):
        runs=parse(lang)
        for arm in ARMS:
            out[lang+'-'+arm]=replay(lang,runs,arm)
            print(lang,arm,out[lang+'-'+arm],flush=True)
        out[lang]=check_class(lang)
    (OUT/'verification.json').write_text(json.dumps(out,indent=2)+'\n')
