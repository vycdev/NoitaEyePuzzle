"""Common correction with panel tables, common table with panel corrections, or neither."""
from collections import Counter
import sys
import json
from itertools import product
from time import process_time,monotonic
from classes import decision
from model834 import Packet, base, cell, compare, prepare, save, OUT, P, rng, init, bits
from four import observations
from slots import process


def combine(first,second,l,panels,mode):
    a,b={},{}
    for p in panels:
        for (pair,i),s in first[p].items():
            e=(pair if mode=='tables' else (p,pair),i if mode=='word' else p*l+i)
            a[e]=a.get(e,-1)&s
    for p in reversed(panels):
        for (pair,i),s in second[p].items():
            index=(p,pair) if mode in ('word','neither') else pair
            j=i+l*p if mode in ('tables','neither') else i
            e=index,j
            if e in b:
                b[e]&=s
            else:
                b[e]=s.copy()
    assert a=={e:bits(v) for e,v in b.items()}
    return a,b


def test(proc,d,l,panels,mode,first,second,sec,limit):
    a,b=combine(first,second,l,panels,mode)
    length=l if mode=='word' else l*(max(panels)+1)
    z,wit=decision(proc,d.c.A,length,a,b,sec,limit)
    if wit:
        w,H=wit
        f=d.c.frame
        for p in panels:
            body=d.wires[p]
            x=init(d.c,body)
            seq=[x]+body[f:]
            for t in range(1,len(seq)-1):
                g,h=seq[t],seq[t-1]
                key=d.B.index(g)%l,d.B.index(h)%l
                shift=w[t%l] if mode=='word' else w[p*l+t%l]
                a=H[key] if mode=='tables' else H[p,key]
                assert seq[t+1] in d.lists[g][(shift+a+d.K[t])%d.c.A]
    return z


def examine(proc,d,l,seconds):
    start=process_time()
    first,second=observations(d,l)
    if not all(all(x.values()) for x in first):
        return dict(status=['edge']*3)
    native=0
    limit=2000000
    singles=[]
    status=[]
    details=[]
    for p in sorted(range(9),key=lambda p:-len(first[p])):
        rem=seconds-native-(process_time()-start)
        if rem<.01 or limit<=0:
            break
        z=test(proc,d,l,[p],'word',first,second,min(.25,rem),limit)
        native+=z.get('cpu',0)
        limit-=z.get('splits',0)
        singles.append([p,z])
        if z['status']=='no':
            return dict(status=['panel']*3,singles=singles,cpu=native,splits=2000000-limit)
    for k,mode in enumerate(('word','tables')):
        rem=seconds-native-(process_time()-start)
        if rem<.01 or limit<=0:
            status.append('skipped')
            continue
        z=test(proc,d,l,range(9),mode,first,second,rem/(2-k),limit)
        native+=z.get('cpu',0)
        limit-=z.get('splits',0)
        details.append([mode,z])
        status.append(z['status'])
    status.append('yes' if ('yes' in status or (len(singles)==9 and
                  all(z['status']=='yes' for _,z in singles))) else 'cap')
    return dict(status=status,singles=singles,details=details,cpu=native,splits=2000000-limit)


def controls(proc):
    r=rng('sharing')
    toy=Counter()
    for trial in range(300):
        m,l=r.choice([4,6]),2
        second=[{(k,i):set(r.sample(range(m),r.randint(1,m))) for k in range(2) for i in range(l)}
                for p in range(2)]
        first=[{key:bits(x) for key,x in row.items()} for row in second]
        for mode in ('word','tables','neither'):
            a,b=combine(first,second,l,range(2),mode)
            n=l if mode=='word' else 2*l
            z,sol=decision(proc,m,n,a,b,1)
            assert z['status']!='cap'
            # Directly enumerate each panel's compatible combinations, then
            # intersect by shared component only.
            projections=[]
            for row in second:
                ok=set()
                for h0,h1,x,y in product(range(m),repeat=4):
                    H=(h0,h1)
                    w=(x,y)
                    if all((H[g]+w[i])%m in allowed for (g,i),allowed in row.items()):
                        ok.add(dict(word=w,tables=H,neither=())[mode])
                projections.append(ok)
            assert bool(set.intersection(*projections))==(sol is not None)
            toy[mode+'_'+z['status']]+=1
    plants=[]
    for cid in range(48):
        l=2+cid%11
        c=cell(cid)
        m=c.A
        book=base.book(c.lang)
        mode=('word','tables','neither')[cid%3]
        H=[{k:r.randrange(m) for k in product(range(l),repeat=2)} for _ in range(9)]
        W=[[r.randrange(m) for i in range(l)] for _ in range(9)]
        if mode=='word':
            W=[W[0]]*9
        if mode=='tables':
            H=[H[0]]*9
        wires=[]
        for p,n in enumerate(P.lengths):
            w=[base.C0[p],66,5][:c.frame]
            g,h=init(c,w),None
            pos=r.randrange(len(book)-n)
            for t,x in enumerate(book[pos:pos+n+1-c.frame]):
                deck=list(c.B)
                deck.remove(g)
                row=r.randrange(m+1) if not t else (H[p][c.B.index(g)%l,c.B.index(h)%l]+W[p][t%l]+c.tape[t])%m
                g,h=deck[c.Q[row][c.C[c.alpha.index(x)]]],g
                w.append(g)
            wires.append(w)
        d=Packet(c,wires)
        a,b=observations(d,l)
        assert all((H[j][k]+W[j][i])%m in s for j,row in enumerate(b) for (k,i),s in row.items())
        z=test(proc,d,l,range(9),mode,a,b,.5,2000000)
        assert z['status'] in ('yes','cap')
        plants.append([cid,l,mode,z])
    print(toy,Counter((r[2],r[3]['status']) for r in plants),flush=True)
    return dict(toy=toy,plants=plants)


def run(proc,eyes):
    base=process_time()
    w,_=prepare(True)
    previous=json.loads((OUT/'main.json').read_text())
    splits={(tag,cid) for tag,cid,_ in previous['comparisons']}
    records=[]
    native=0
    cap=440 if eyes else 80
    counts=Counter()
    for tag,v,perm in compare(w):
        if (tag=='eyes')!=eyes:
            continue
        ids=range(48) if eyes else [min(cid for name,cid in splits if tag==name)]
        for cid in ids:
            d=Packet(cell(cid,perm),v,perm)
            assert not d.forbidden
            for l in (range(2,13) if eyes else [12]):
                rem=cap-native-(process_time()-base)
                if rem<1:
                    z=dict(status=['skipped']*3)
                else:
                    z=examine(proc,d,l,min(rem-.75,3.8 if eyes else 4.5))
                records.append([tag,cid,l,z])
                native+=z.get('cpu',0)
                counts[tuple(z['status'])]+=1
            if not eyes or cid%4==3:
                print(tag,cid,counts,round(native+process_time()-base,2),flush=True)
    return dict(rows=records,cpu=native+process_time()-base)


if __name__=='__main__':
    mode=sys.argv[1]
    wall=monotonic()
    with process() as proc:
        if mode=='controls':
            prepare()
            output=controls(proc)
        else:
            output=run(proc,mode=='eyes')
    save('sharing_'+mode,dict(wall=monotonic()-wall,**output))
