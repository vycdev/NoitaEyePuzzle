"""All binary corrections and at most two nonconstant positions."""
from collections import Counter
from itertools import product,combinations
from time import process_time, monotonic
import sys
import json
from hashlib import sha256
from books import test
from model834 import Packet, base, cell, compare, prepare, save, OUT, P, rng, init
from slots import process


def norm(w,m):
    return bytes(65+(x-w[0])%m for x in w)


def menu(m,l,unit=False):
    # First normalize nonzero deviations from the dominant value.
    binary={bytes([65])*l}
    for b in ([1,m-1] if unit else range(1,m)):
        for mask in range(1,1<<(l-1)):
            binary.add(bytes([65]+[65+(b if mask>>i&1 else 0) for i in range(l-1)]))
    assert len(binary)==1+(2 if unit else m-1)*((1<<(l-1))-1)
    rare=set()
    if not unit:
        for i,j in combinations(range(l),2):
            for x,y in product(range(m),repeat=2):
                v=[0]*l
                v[i],v[j]=x,y
                rare.add(norm(v,m))
    union=binary|rare
    # Second route chooses the dominant value after fixing digit 0.
    alt=set()
    for step in (range(1,2) if unit else range(1,m)):
        for vector in product([0,step],repeat=l):
            alt.add(norm(vector,m))
    assert alt==binary
    if not unit:
        for dominant in range(m):
            # A nonzero dominant value has one exception already at phase 0.
            k=1 if dominant else 2
            for places in combinations(range(1,l),k):
                for entries in product(range(m),repeat=k):
                    v=[0]+[dominant]*(l-1)
                    for i,x in zip(places,entries):
                        v[i]=x
                    alt.add(bytes(65+t for t in v))
    assert alt==union
    return union,dict(binary=len(binary),sparse=len(rare),unique=len(union))


def controls(p):
    for m in (4,6):
        for l in range(3,7):
            expected=set()
            for rest in product(range(m),repeat=l-1):
                w=(0,)+rest
                if len(set(w))<=2 or max(Counter(w).values())>=l-2:
                    expected.add(bytes(65+v for v in w))
            assert expected==menu(m,l)[0]
    rows=[]
    for cid in range(48):
        r=rng('sparse',cid)
        c=cell(cid)
        m,f=c.A,c.frame
        l=6+cid%7
        first=r.randrange(m+1)
        if cid%2:
            pair=r.sample(range(m),2)
            word=[r.choice(pair) for _ in range(l)]
        else:
            word=[r.randrange(m)]*l
            for i in r.sample(range(l),2):
                word[i]=(word[i]+r.randrange(1,m))%m
        X,Y=[[r.randrange(m) for j in c.B] for _ in range(2)]
        H={(g,h):(X[g]-Y[h])%m for g,h in product(c.B,repeat=2)}
        wires=[]
        book=base.book(c.lang)
        for panel,n in enumerate(P.lengths):
            w=[base.C0[panel],66,5][:f]
            g,h=init(c,w),None
            pos=r.randrange(len(book)-n)
            for t,ch in enumerate(book[pos:pos+n+1-f]):
                deck=list(c.B)
                deck.remove(g)
                row=first if t==0 else (H[g,h]+word[t%l]+c.tape[t])%m
                g,h=deck[c.Q[row][c.C[c.alpha.index(ch)]]],g
                w.append(g)
            wires.append(w)
        d=Packet(c,wires)
        d.physical(first,word,H,l)
        panel={norm(word,m)}
        for _ in range(100):
            step=r.randrange(1,m)
            panel.add(norm([r.choice([0,step]) for i in range(l)],m))
        z=test(p,d,l,b''.join(sorted(panel)),1)
        assert z['status'] in ('yes','cap')
        rows.append([cid,l,z])
    print(Counter(z['status'] for _,_,z in rows),flush=True)
    return dict(toy=8,plants=rows)


def run(p,eyes):
    start=process_time()
    w,_=prepare(True)
    previous=json.loads((OUT/'main.json').read_text())
    splits={(tag,cid) for tag,cid,_ in previous['comparisons']}
    jobs={}
    for tag,v,perm in compare(w):
        if (tag=='eyes')!=eyes:
            continue
        ids=P.IDS if eyes else [min(cid for name,cid in splits if tag==name)]
        for cid in ids:
            jobs[tag,cid]=Packet(cell(cid,perm),v,perm)
    records,menus=[],{}
    native=0
    cap=480 if eyes else 80
    counts=Counter()
    for l in range(6,13):
        for m in sorted(set(d.c.A for d in jobs.values())):
            options,stats=menu(m,l,not eyes)
            data=b''.join(sorted(options))
            stats['sha256']=sha256(data).hexdigest()
            menus[f'{m}_{l}']=stats
            for (tag,cid),d in jobs.items():
                if d.c.A!=m:
                    continue
                rem=cap-native-(process_time()-start)
                if rem<1:
                    z=dict(status='skipped')
                else:
                    z=test(p,d,l,data,min(rem-.75,28 if eyes else 1))
                records.append([tag,cid,l,z])
                native+=z.get('cpu',0)
                counts[z['status']]+=1
        print(l,stats['unique'],counts,round(native+process_time()-start,2),flush=True)
    return dict(menus=menus,rows=records,cpu=native+process_time()-start)


if __name__=='__main__':
    mode=sys.argv[1]
    wall=monotonic()
    with process('book') as p:
        if mode=='controls':
            prepare()
            output=controls(p)
        else:
            output=run(p,mode=='eyes')
    save('sparse_'+mode,dict(wall=monotonic()-wall,**output))
