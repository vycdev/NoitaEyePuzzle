"""Run from repository root with python3 -B scripts/work/W629/screen.py."""
import hashlib, itertools as it, json, random, sys, time, unicodedata
from collections import Counter
from pathlib import Path
sys.path.insert(0,'scripts/work/W615')
import crib as c

OUT=Path('results/work/W629')
N=c.NAMES
S=[unicodedata.normalize('NFC',s).upper().split() for s in (
    'A NEW WELL HIDDEN BIOME','NEW WORK IN PROGRESS AREA','DEEP UNDERGROUND',
    'MAKES A SECRET RITUAL EASIER')]
MODES=['letters','words']
ARMS=['start','after24','all']


def rng(a,i):
    return random.Random(int.from_bytes(hashlib.sha256(f'W629|{a}|{i}'.encode()).digest(),'big'))


def templates(mode,i=0):
    r=rng(mode,i)
    slots=[s[:] for s in S]
    if i and mode=='words':
        for s in slots: r.shuffle(s)
    if mode=='letters':
        d={}
        for w in it.chain(S[0],S[2],S[3],S[1]):
            if w not in d:
                chars=list(w)
                if i: r.shuffle(chars)
                d[w]=''.join(chars)
        slots=[list(''.join(d[w] for w in s)) for s in S]
    out=[]
    for h in range(2):
        t=[]
        for key,g in it.groupby(slots[h]+slots[2]+slots[3]):
            t.extend((key,j%2) for j,_ in enumerate(g))
        out.append(t)
    return out,[len(s) for s in slots]


def shuffle(x,i):
    r=rng('N',i)
    y=[]
    for v in x:
        while True:
            w=v[:]
            r.shuffle(w)
            if all(a!=b for a,b in zip([c.HEAD]+w,w)): break
        assert sorted(v)==sorted(w)
        y.append(w)
    return y


def slot(j,lens):
    for h in range(2):
        for k,label in zip((h,2,3),['opening','place','action']):
            if j<lens[k]: return 'AB'[h]+'.'+label
            j-=lens[k]
    return 'full'


def bindings(t,lens,k):
    a,b=t
    x=set(a[:k])
    y=set(b[:max(0,k-len(a))])
    u=set(a[:lens[0]])&x
    v=set(b[:lens[1]])&y
    return [len(u&v),len((u&y)|(v&x)),len(x&y)]


def positions(x,t):
    a,b=map(len,t)
    for p,q in it.permutations(range(9),2):
        for j in range(min(len(x[p])-a,len(x[q])-b)+1):
            yield p,q,j,x[p][j:j+a],x[q][j:j+b]


def scan(x,t,lens):
    a,b=t
    ref=c.code(a+b)
    stats={arm:dict(n=0,first=Counter(),best=-1,ties=[],hits=[],unlinked=0,
                    bindings_max=[0]*3,local=[Counter(),Counter()]) for arm in ARMS}
    singles=[{},{}]
    for h,z in enumerate(t):
        for p,row in enumerate(x):
            for j in range(len(row)-len(z)+1):
                w=row[j:j+len(z)]
                k=c.prefix(c.code(z),c.code(w))
                assert k==c.conflict(z,w)[0]
                singles[h][p,j]=k
    for p,q,j,u,v in positions(x,t):
        w=u+v
        k=c.prefix(ref,c.code(w))
        kk,i,why=c.conflict(a+b,w)
        assert k==kk
        coord=[N[p],N[q],j+1]
        ka,kb=singles[0][p,j],singles[1][q,j]
        for arm in ['all']+({0:['start'],23:['after24']}.get(j,[])):
            s=stats[arm]
            s['n']+=1
            s['first'][slot(k,lens)]+=1
            s['local'][0][ka]+=1
            s['local'][1][kb]+=1
            s['unlinked']+=int(ka==len(a) and kb==len(b))
            s['bindings_max']=list(map(max,s['bindings_max'],bindings(t,lens,k)))
            if k==len(ref): s['hits'].append(coord)
            elif k>=s['best']:
                if k>s['best']: s.update(best=k,ties=[])
                s['ties'].append(coord+[i,k,why])
    local=[]
    for z,d in zip(t,singles):
        best=max(d.values())
        local.append(dict(n=len(d),best=best,hist=Counter(d.values()),
                          ties=[[N[p],j+1] for (p,j),k in d.items() if k==best],
                          hits=[[N[p],j+1] for (p,j),k in d.items() if k==len(z)]))
    return dict(arms=stats,single=local,lens=lens,bindings=bindings(t,lens,len(ref)))


def fast(x,t):
    # All joint matches must pass every within-entry equality, then the joint code.
    a,b=t
    aa,bb=map(len,t)
    ref=c.code(a+b)
    local=[]
    for z in t:
        edges=[(i,k) for i,k in enumerate(c.code(z)) if i!=k]
        d={}
        for p,row in enumerate(x):
            for j in range(len(row)-len(z)+1):
                if all(row[j+i]==row[j+k] for i,k in edges):
                    d.setdefault(j,[]).append(p)
        local.append(d)
    hits=[]
    for j in local[0].keys() & local[1].keys():
        for p,q in it.product(local[0][j],local[1][j]):
            if p!=q and c.code(x[p][j:j+aa]+x[q][j:j+bb])==ref:
                hits.append([N[p],N[q],j+1])
    return sorted(hits)


def plants(mode,t):
    a,b=t
    r=rng('plant-'+mode,1)
    for i in range(24):
        p,q=r.sample(range(9),2)
        j=[0,23,11,100-max(map(len,t))][i%4]
        ranks=r.sample(range(83),83)
        rows=[list(range(83))+list(range(17)) for _ in N]
        for h,z in zip([p,q],[c.code(a+b)[:len(a)],c.code(a+b)[len(a):]]):
            rows[h][j:j+len(z)]=[ranks[k] for k in z]
        def check(ok):
            w=rows[p][j:j+len(a)]+rows[q][j:j+len(b)]
            assert (c.conflict(a+b,w)[0]==len(w))==ok
            assert ([N[p],N[q],j+1] in fast(rows,t))==ok
        check(True)
        if i<12:
            rows[p][j+1]=rows[p][j]
        else:
            key=next(k for k in b if k in a)
            for h,k in enumerate(b):
                if k==key: rows[q][j+h]=ranks[-1]
            assert c.code(b)==c.code(rows[q][j:j+len(b)])
        check(False)


def main():
    start=time.monotonic()
    forms={m:templates(m) for m in MODES}
    for m,(t,_) in forms.items(): plants(m,t)
    x=c.eyes()
    report=dict(lengths=list(map(len,x)),head_rank=c.HEAD)
    counts={}
    for m,(t,lens) in forms.items():
        s=report[m]=scan(x,t,lens)
        assert fast(x,t)==sorted(s['arms']['all']['hits'])
        counts[m]=[len(s['arms'][a]['hits']) for a in ARMS]
    dist={m:{kind:[Counter() for _ in ARMS] for kind in ['N','text']} for m in MODES}
    for i in range(1,1000):
        y=shuffle(x,i)
        for m,(t,lens) in forms.items():
            for kind,z,v in [('N',y,t),('text',x,templates(m,i)[0])]:
                h=fast(z,v)
                for d,n in zip(dist[m][kind],[sum(u[2]==j for u in h) for j in [1,24]]+[len(h)]):
                    d[n]+=1
    assert all(not any(v) for v in counts.values()),'inspect positive, compute Holm'
    report.update(null=dist,seconds=time.monotonic()-start)
    (OUT/'screen.json').write_text(json.dumps(report,indent=1)+'\n')
    print(counts,dist,report['seconds'])


if __name__=='__main__': main()
