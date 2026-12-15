"""Different start positions on the same cyclic word, fixed generator time."""
import json
import sys
from itertools import product,combinations
from time import process_time,monotonic
from collections import Counter
from model834 import Packet, base, cell, compare, prepare, save, OUT, P, rng, init, bits
from slots import process
from classes import decision
from four import observations

PANELS=(4,5,7,2,6,8,1,3,0)


def pairs(first,second,l,panels):
    """Only the relative phase matters for a local conflict between two panels."""
    allowed={}
    for i,j in combinations(panels,2):
        ok=set()
        # A panel outside the initial four can already be impossible.
        # Its empty mask might have no counterpart in the other panel.
        if not (all(first[i].values()) and all(first[j].values())):
            assert not (all(second[i].values()) and all(second[j].values()))
            allowed[i,j]=ok
            continue
        for delta in range(l):
            left=all(mask & first[i].get((key,(t+delta)%l),-1)
                     for (key,t),mask in first[j].items())
            right=all((key,(t-delta)%l) not in second[j] or
                      not s.isdisjoint(second[j][key,(t-delta)%l])
                      for (key,t),s in second[i].items())
            assert left==right
            if left:
                ok.add(delta)
        allowed[i,j]=ok
    return allowed


def merge(first,second,l,offsets):
    a,b={},{}
    for panel,s in offsets.items():
        for (pair,t),mask in first[panel].items():
            e=pair,(t+s)%l
            a[e]=a.get(e,-1)&mask
    for panel,s in reversed(list(offsets.items())):
        for (pair,t),row in second[panel].items():
            e=pair,(s+t if s+t<l else s+t-l)
            if e not in b:
                b[e]=row.copy()
            else:
                b[e]&=row
    assert a=={e:bits(v) for e,v in b.items()}
    return a,b


def verify(d,l,off,wit):
    digits,H=wit
    for p,s in off.items():
        c=d.c
        v=d.wires[p]
        start=c.B[0] if c.frame==1 else v[2]
        for j in range(c.frame+1,len(v)):
            t=j-c.frame
            g=v[j-1]
            h=v[j-2] if t>1 else start
            r=(H[d.B.index(g)%l,d.B.index(h)%l]+d.K[t]+digits[(t+s)%l])%c.A
            assert v[j] in d.lists[g][r]


def examine(proc,d,l,seconds,extend=True,limit=2000000):
    start=process_time()
    first,second=observations(d,l)
    if any(not all(first[p].values()) for p in PANELS[:4]):
        assert any(not all(second[p].values()) for p in PANELS[:4])
        return dict(status='edge',within=l**3)
    allowed=pairs(first,second,l,PANELS)
    work=Counter()
    native=0
    proof=[]
    def visit(off):
        nonlocal native
        if work['splits']>=limit or seconds-native-(process_time()-start)<0.02:
            return 'cap'
        if len(off)>=4:
            a,b=merge(first,second,l,off)
            if not all(a.values()):
                work['multi']+=1
                return 'no'
            rem=seconds-native-(process_time()-start)
            z,sol=decision(proc,d.c.A,l,a,b,min(.15,max(.001,rem)),limit-work['splits'])
            work['splits']+=z.get('splits',0)
            native+=z.get('cpu',0)
            if z['status']=='no':
                work['proof']+=1
                work['nodes']+=z['replay']
                return 'no'
            if sol:
                verify(d,l,off,sol)
                work['witness']+=1
                if len(off)==9 or not extend:
                    return 'yes'
            elif len(off)==9 or not extend:
                return 'cap'
            else:
                # A proof after adding a panel also rejects this prefix.
                work['intermediate_cap']+=1
            if len(off)==4:
                work['extended']+=1
        if work['splits']>=limit:
            return 'cap'
        panel=PANELS[len(off)]
        work['splits']+=1
        capped=False
        for s in range(l):
            if any((s-x)%l not in allowed[p,panel] for p,x in off.items()):
                if len(off)<4:
                    work['early']+=l**(3-len(off))
                continue
            result=visit({**off,panel:s})
            if result=='yes':
                return 'yes'
            if result=='cap':
                capped=True
        return 'cap' if capped else 'no'
    status=visit({PANELS[0]:0})
    return dict(status=status,work=work,cpu=native)


def controls(proc):
    assert not pairs([{(0,0):3},{(1,1):0}],[{(0,0):{0,1}},{(1,1):set()}],2,[0,1])[0,1]
    r=rng('offsets')
    toy=Counter()
    for _ in range(160):
        m,l=r.choice([4,6]),r.choice([2,3])
        keys=list(range(2))
        a=[{(g,t):r.randrange(1,1<<m) for g,t in product(keys,range(l)) if r.random()<.7}
           for _ in range(3)]
        b=[{e:{x for x in range(m) if z>>x&1} for e,z in row.items()} for row in a]
        allow=pairs(a,b,l,range(3))
        possible=set()
        for x,y in product(range(l),repeat=2):
            shift={0:0,1:x,2:y}
            left,right=merge(a,b,l,shift)
            if all(left.values()):
                assert all((shift[j]-shift[i])%l in ok for (i,j),ok in allow.items())
                z,wit=decision(proc,m,l,left,right,1)
                assert z['status']!='cap'
                if wit:
                    possible.add((x,y))
        # Unnormalized offsets and all words. H is intersected independently.
        for offsets in product(range(l),repeat=3):
            found=False
            for w in product(range(m),repeat=l):
                table=[set(range(m)) for p in keys]
                for p,row in enumerate(b):
                    for (g,t),s in row.items():
                        table[g]&={(q-w[(t+offsets[p])%l])%m for q in s}
                if all(table):
                    found=True
                    break
            assert found==(((offsets[1]-offsets[0])%l,(offsets[2]-offsets[0])%l) in possible)
            toy['yes' if found else 'no']+=1
    plants=[]
    for cid in range(48):
        l=2+cid%11
        c=cell(cid)
        m,f=c.A,c.frame
        digits=[r.randrange(m) for _ in range(l)]
        offsets=[r.randrange(l) for _ in range(9)]
        offsets[5]=(offsets[4]+1)%l
        H={(x,y):r.randrange(m) for x,y in product(range(l),repeat=2)}
        book=base.book(c.lang)
        r0=r.randrange(m+1)
        wires=[]
        for p,n in enumerate(P.lengths):
            w=[base.C0[p],66,5][:f]
            g,h=init(c,w),None
            pos=r.randrange(len(book)-n)
            for t,x in enumerate(book[pos:pos+n+1-f]):
                deck=list(c.B)
                deck.remove(g)
                row=r0 if not t else (H[c.B.index(g)%l,c.B.index(h)%l]+digits[(t+offsets[p])%l]+c.tape[t])%m
                g,h=deck[c.Q[row][c.C[c.alpha.index(x)]]],g
                w.append(g)
            wires.append(w)
        d=Packet(c,wires)
        verify(d,l,dict(enumerate(offsets)),(digits,H))
        shifted={p:(offsets[p]-offsets[4])%l for p in PANELS}
        verify(d,l,shifted,(digits[offsets[4]:]+digits[:offsets[4]],H))
        first,second=observations(d,l)
        a,b=merge(first,second,l,shifted)
        z,wit=decision(proc,m,l,a,b,.3)
        if wit:
            verify(d,l,shifted,wit)
        detail=examine(proc,d,l,.4)
        assert z['status'] in ('yes','cap') and detail['status'] in ('yes','cap')
        plants.append([cid,l,z,detail])
    print(toy,Counter(z[-1]['status'] for z in plants),flush=True)
    return dict(toy=toy,plants=plants)


def run(proc,eyes):
    base=process_time()
    w,_=prepare(True)
    previous=json.loads((OUT/'main.json').read_text())
    splits={(tag,cid) for tag,cid,_ in previous['comparisons']}
    records=[]
    native=0
    cap=378 if eyes else 80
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
                    z=dict(status='skipped')
                else:
                    z=examine(proc,d,l,min(rem-.75,3 if eyes else 4),eyes)
                records.append([tag,cid,l,z])
                native+=z.get('cpu',0)
                counts[z['status']]+=1
            if not eyes or cid%4==3:
                print(tag,cid,counts,round(native+process_time()-base,2),flush=True)
    return dict(rows=records,cpu=native+process_time()-base)


if __name__=='__main__':
    mode=sys.argv[1]
    wall=monotonic()
    with process() as proc:
        if mode=='retry':
            w,_=prepare(True)
            prev=json.loads((OUT/'origins_eyes.json').read_text())
            rows=[]
            for tag,cid,l,z in prev['rows']:
                if z['status']=='cap':
                    d=Packet(cell(cid),w)
                    result=examine(proc,d,l,60,True,2000000-z['work']['splits'])
                    rows.append([cid,l,result])
            print(rows,flush=True)
            output=dict(rows=rows)
        elif mode=='controls':
            prepare()
            output=controls(proc)
        else:
            output=run(proc,mode=='eyes')
    save('origins_'+mode,dict(wall=monotonic()-wall,**output))
