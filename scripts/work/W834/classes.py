"""Smallest card-slot period compatible with each word period.
Use W804's general difference search with W816's two proof interpreters."""
from time import process_time,monotonic
from collections import Counter,defaultdict
from itertools import product
import sys
import json
from model834 import Packet, base, cell, compare, prepare, save, OUT, P, rng, init
from graph import bits
from slots import process, solve


def decision(p,m,l,a,b,sec,limit=2000000):
    assert a=={e:bits(v) for e,v in b.items()}
    if not all(a.values()):
        return dict(status='edge'),None
    # Eliminate every pair which can accommodate arbitrary digits, then restore it.
    rows=defaultdict(list)
    for k,i in b:
        rows[k].append(i)
    active={}
    for k,line in rows.items():
        if len(line)==1:
            continue
        if len(line)==2:
            i,j=line
            if len({(x-y)%m for x in b[k,i] for y in b[k,j]})==m:
                continue
        active[k]=len(active)
    if active:
        assert len(active)+l<=512
        x={(active[k],i):v for (k,i),v in a.items() if k in active}
        y={(active[k],i):v for (k,i),v in b.items() if k in active}
        z,wit=solve(p,m,(len(active),l,0),x,y,sec,limit)
        if not wit:
            return z,None
        digits=[(-v)%m for v in wit[1]]
    else:
        z=dict(status='yes',splits=0)
        digits=[0]*l
    H={}
    for k,line in rows.items():
        options=set(range(m))
        for i in line:
            options&={(x-digits[i])%m for x in b[k,i]}
        assert options
        H[k]=min(options)
    return z,(digits,H)


def trial(p,d,k,l,sec,limit=2000000):
    a,b={},{}
    m=d.c.A
    rank={g:i%k for i,g in enumerate(d.c.B)}
    for _,t,(g,h),z in d.raw:
        key=(rank[g],rank[h]),(t%l if l else t-1)
        a[key]=a.get(key,(1<<m)-1)&z
    groups={v:j for j in range(k) for v in d.B[j::k]}
    for (panel,t),((g,h),s) in d.rev.items():
        key=(groups[g],groups[h]),(t-(t//l)*l if l else t-1)
        if key in b:
            b[key]&=s
        else:
            b[key]=s.copy()
    z,wit=decision(p,m,l or max(map(len,d.ys))-1,a,b,sec,limit)
    if wit:
        w,H=wit
        table={(x,y):H[d.B.index(x)%k,d.B.index(y)%k] for _,_,(x,y),_ in d.raw}
        d.physical(min(d.reset),w if l else [0]+w,table,l)
    return z


def practice(p):
    r=rng('class')
    toy=Counter()
    for _ in range(600):
        m=r.choice((4,6))
        l=r.randrange(1,5)
        b={(g,i):set(r.sample(range(m),r.randint(1,m))) for g in range(4)
           for i in range(l) if r.random()<.85}
        a={e:bits(b[e]) for e in reversed(b)}
        def works(w):
            table=defaultdict(lambda:set(range(m)))
            for (g,i),s in b.items():
                table[g]&={(x-w[i])%m for x in s}
                if not table[g]:
                    return False
            return True
        truth=any(works(w) for w in product(range(m),repeat=l))
        z,proof=decision(p,m,l,a,b,1)
        assert z['status']!='cap' and (proof is not None)==truth
        toy[z['status']]+=1
    rows=[]
    for cid in range(48):
        c=cell(cid)
        L=2+cid%11
        K=r.choice([v for v in (4,7,10,12,16,19,23,29) if v!=L])
        m,f=c.A,c.frame
        digits=[r.randrange(m) for i in range(L)]
        first=r.randrange(m+1)
        data=[r.randrange(m) for i in range(K*K)]
        H={(x,y):data[i%K*K+j%K] for i,x in enumerate(c.B) for j,y in enumerate(c.B)}
        book=base.book(c.lang)
        wires=[]
        for panel,n in enumerate(P.lengths):
            w=[base.C0[panel],66,5][:f]
            g,h=init(c,w),None
            pos=r.randrange(len(book)-n)
            for t,x in enumerate(book[pos:pos+n+1-f]):
                deck=list(c.B)
                deck.remove(g)
                row=first if t==0 else (H[g,h]+digits[t%L]+c.tape[t])%m
                g,h=deck[c.Q[row][c.C[c.alpha.index(x)]]],g
                w.append(g)
            wires.append(w)
        d=Packet(c,wires)
        d.physical(first,digits,H,L)
        tests=[trial(p,d,K,l,.25) for l in (L,None)]
        assert all(z['status'] in ('yes','cap') for z in tests)
        rows.append([cid,K,L,tests])
    print(toy,Counter(z['status'] for _,_,_,pair in rows for z in pair),flush=True)
    return dict(toy=toy,plants=rows)


def run(p,eyes):
    start=process_time()
    w,_=prepare(True)
    previous=json.loads((OUT/'main.json').read_text())
    known={(tag,cid):dict(zip(previous['order'],z)) for tag,cid,z in previous['comparisons']}
    for row in previous['eyes']:
        known['eyes',row['cid']]={k:v['status'] for k,v in row['tests'].items()}
    output=[]
    details=[]
    tallies=Counter()
    native=0
    budget=450 if eyes else 80
    for tag,v,perm in compare(w):
        if (tag=='eyes')!=eyes:
            continue
        ids=[i for i in range(48) if (tag,i) in known]
        for cid in ids if eyes else ids[:1]:
            d=Packet(cell(cid,perm),v,perm)
            best={}
            free_no=set()
            for l in [None]+list(range(2,13)):
                label=str(l or 'clock')
                if known[tag,cid][label]=='edge':
                    best[label]=[None,None]
                    tallies['all_bad']+=1
                    continue
                assert known[tag,cid][label]=='yes'
                low=None
                high=83
                for k in range(1,83 if eyes else 13):
                    # Free-clock rejections apply to every shorter period.
                    # On the Eyes all K=L<=12 had empty edges in Follow-up 2.
                    if k in free_no or (eyes and k==l):
                        continue
                    rem=budget-(process_time()-start+native)
                    if rem<1:
                        z=dict(status='skipped')
                    else:
                        z=trial(p,d,k,l,min(rem-0.8,0.8 if eyes else 0.1))
                    native+=z.get('cpu',0)
                    status=z['status']
                    details.append([tag,cid,label,k,z])
                    tallies[status]+=1
                    if status in ('no','edge'):
                        if l is None:
                            free_no.add(k)
                        continue
                    if low is None:
                        low=k
                    if status=='yes':
                        high=min(k,high)
                        if eyes:
                            break
                    if status=='skipped':
                        break
                best[label]=[low or (83 if eyes else 13),high]
            output.append([tag,cid,best])
            print(tag,cid,best,tallies,round(native+process_time()-start,2),flush=True)
    return dict(summary=output,details=details,counts=tallies,cpu=native+process_time()-start)


if __name__=='__main__':
    mode=sys.argv[1]
    wall=monotonic()
    with process() as p:
        if mode=='controls':
            prepare()
            result=practice(p)
        else:
            result=run(p,mode=='eyes')
    save('classes_'+mode,dict(wall=monotonic()-wall,**result))
