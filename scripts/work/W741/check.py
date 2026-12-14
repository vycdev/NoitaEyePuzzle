"""Generate controls independently. Collect counts only on the Eye decision arm."""
from itertools import combinations, product
import random
import json
import subprocess
import time
import resource
import sys
from literal import (DECKS, GEN, OUT, ALPH, eyes, check_deal, excerpt,
                     texts, phys, plants, load)

CAP=5_000_000


def query(deck, A, messages, h=-1):
    return ' '.join(map(str,[len(deck),A,len(messages),CAP,h]+deck+
                            [x for p in messages for x in [len(p)]+list(p)]))


def run(exe,lines):
    beg=resource.getrusage(resource.RUSAGE_CHILDREN)
    wall=time.monotonic()
    child=subprocess.run([str(GEN/exe)],input='\n'.join(lines)+'\n',text=True,
                         stdout=subprocess.PIPE,check=True)
    end=resource.getrusage(resource.RUSAGE_CHILDREN)
    dt=end.ru_utime+end.ru_stime-beg.ru_utime-beg.ru_stime
    rows=child.stdout.splitlines()
    assert len(rows)==len(lines)
    return [json.loads(r) if 'CAP' not in r else dict(cap=r) for r in rows], dict(cpu=dt,wall=time.monotonic()-wall)


def compare(lines):
    first,t1=run('event',lines)
    second,t2=run('words',lines)
    for i,(a,b) in enumerate(zip(first,second)):
        if isinstance(a,dict) or isinstance(b,dict):
            print('CAP',i,isinstance(a,dict),isinstance(b,dict),flush=True)
            continue
        assert [x[0] for x in a[:-3]]==[x[0] for x in b[:-3]] and a[-3:-1]==b[-3:-1], (i,a,b)
    return first, second, [t1,t2]


def oracle(n,A,deck,L):
    """For every bank enumerate emissions by forward physical letters and speeds.
    Index each accepted string by all possible (bank,space) pairs as bitsets.
    """
    lookup={}
    slots=[0]*n
    keys=0
    for bank in combinations(range(n),A):
        speeds=[d for d in range(1,n) if all((t+d)%n not in bank for t in bank)]
        if not speeds:
            continue
        for h in bank:
            mask=1<<keys
            keys+=1
            slots[h]|=mask
            def emit(c,live,d,space):
                for x in bank:
                    if x==h and space:
                        continue
                    w=c+(live[x],)
                    lookup[w]=lookup.get(w,0)|mask
                    if len(w)<L:
                        for k in speeds if x==h else [d]:
                            emit(w,live[k:]+live[:k],k,x==h)
            for step in speeds:
                emit((),deck,step,True)
    return lookup,slots,keys


def tiny(rng):
    tasks=[]
    expected=[]
    stats=[]
    for n,A,L in [(5,2,5),(7,3,4),(7,2,4),(11,4,3),(11,5,3),(11,3,3)]:
        deck=list(range(n));rng.shuffle(deck)
        lookup,slots,keys=oracle(n,A,deck,L)
        def hs(w):
            return sum(1<<j for j,x in enumerate(slots) if x&w)
        words=list(product(range(n),repeat=L))
        good=[w for w in words if w in lookup]
        cross=independent=0
        for w in words:
            cardinality=bin(hs(lookup.get(w,0))).count('1')
            tasks.append(query(deck,A,[w]))
            expected.append((cardinality,cardinality))
        pairs=list(product(good,repeat=2)) if len(good)<=100 else [(rng.choice(good),rng.choice(good)) for _ in range(1200)]
        for a,b in pairs:
            either=hs(lookup[a])&hs(lookup[b])
            both=hs(lookup[a]&lookup[b])
            independent+=bool(both)
            cross+=bool(either and not both)
            tasks.append(query(deck,A,[a,b]))
            expected.append((bin(either).count('1'),bin(both).count('1')))
        stats.append(dict(n=n,A=A,L=L,keys=keys,singles=len(words),possible=len(good),
                          pairs=len(pairs),pass_pairs=independent,bank_conflicts=cross))
    assert sum(x['bank_conflicts'] for x in stats)>0
    a,b,times=compare(tasks)
    for i,(row,exp) in enumerate(zip(a,expected)):
        assert tuple(row[-3:-1])==exp and not isinstance(b[i],dict),(i,row,exp,tasks[i])
    return dict(cases=len(tasks),counts=stats,times=times)


def plant(book,alpha,deck,f,A,rng):
    scale=rng.randrange(1,83)
    base=rng.randrange(83)
    slots=[(base+2*scale*i)%83 for i in range(A)]
    rng.shuffle(slots)
    reads=dict(zip(alpha,slots))
    h=reads[' ']
    steps=[i*scale%83 for i in (1,-1,3,-3,5,-5,7,-7)]
    assert all((s+d)%83 not in slots for s in slots for d in steps)
    wires=[];hint=[]
    used=set()
    for i,n in enumerate(plants.LENS['c'+str(f)]):
        p=excerpt(book,n,rng)
        if i==0:p=p[:-2].rstrip()+'A'*(n-1-len(p[:-2].rstrip()))+' '
        c=[]
        live=deck[:]
        u=0
        j=rng.randrange(len(steps))
        d=steps[j]
        for x in p:
            if x==' ':
                j=(j+1)%len(steps); d=steps[j]
            hint.append(d)
            used.add(d)
            r=reads[x]
            c.append(live[r])
            assert deck[(r+u)%83]==c[-1]
            u=(u+d)%83
            live=live[d:]+live[:d]
        assert len(c)==n and all(a!=b for a,b in zip(c,c[1:]))
        # W722's formula agrees on constant-speed words without space swaps.
        first=p.split(' ')[0]
        d0=steps[(j-p.count(' '))%len(steps)]
        assert c[:len(first)]==phys.encrypt(83,deck,d0,h,[reads[x] for x in first],[])
        wires.append(c)
    assert len(used)==8
    return wires,h,hint


def large(rng,guided=False):
    tasks=[];tags=[]
    for alpha,book in zip(ALPH,texts()):
        for (b,deck),f,A in product(DECKS.items(),(1,3),(27,30,37)):
            if len(alpha)>A:continue
            packet,h,hint=plant(book,alpha,deck,f,A,rng)
            neg=[]
            for p in packet:
                w=[rng.randrange(83)]
                for _ in p[1:]:
                    a=rng.randrange(82)
                    w.append(a+(a>=w[-1]))
                neg.append(w)
            fault=[p[:] for p in packet]
            fault[0][1]=fault[0][0]
            tags.append([len(alpha),b,f,A])
            if guided:
                tasks.append(query(deck,A,packet,-h-2)+' '+' '.join(map(str,hint)))
                continue
            tasks.extend(query(deck,A,m) for m in [packet,neg,[fault[0]]])
            tasks.append(query(deck,A,packet,h))
    a,b,times=compare(tasks)
    if guided:
        for r in a+b:
            assert r[-2]==1 and all(v[0]==1 for v in r[:-3])
        return dict(tags=tags,times=times,nodes=[[x[-1],y[-1]] for x,y in zip(a,b)])
    counts=[]
    for i,x in enumerate(tags):
        item=dict(tag=x)
        for t,m in enumerate(['full','null','fault','given_h']):
            pair=a[4*i+t],b[4*i+t]
            item[m]=[r if isinstance(r,dict) else dict(joint=r[-2],possible=sum(int(y[0]>0) for y in r[:-4]),nodes=r[-1]) for r in pair]
        counts.append(item)
    return dict(counts=counts,times=times)


def controls(name):
    rng=random.Random(741)
    sm=tiny(rng);print(sm,flush=True)
    if name=='guided':
        result=large(rng,True)
        print(result)
        (OUT/'guided.json').write_text(json.dumps(result)+'\n')
        return
    lg=large(rng);print(lg['times'],flush=True)
    (OUT/(name+'.json')).write_text(json.dumps(dict(tiny=sm,large=lg),indent=1)+'\n')


    for c in lg['counts']:
        for k in ('full','given_h','fault','null'):
            for r in c[k]:
                if 'cap' in r:
                    print(c['tag'],k,'CAP')
                elif k=='fault':assert not r['joint']
                elif k=='null':assert not r['possible']
                else:assert r['joint'] and r['possible']==9


def decision():
    check_deal()
    wires=eyes()
    lines=[];tags=[]
    for (b,deck),f,A in product(DECKS.items(),(1,3),(27,30,37)):
        tags.append([b,f,A])
        lines.append(query(deck,A,[p[f:] for p in wires]))
    a,b,times=compare(lines)
    for k,p,q in zip(tags,a,b):
        if isinstance(p,list) and isinstance(q,list):
            print(k,p[-3:],q[-1],[r[4] for r in p[:-4]],[r[0] for r in p[:-4]])
    print(times)
    (OUT/'decision.json').write_text(json.dumps(dict(times=times,tags=tags,event=a,words=b))+'\n')


if __name__=='__main__':
    if sys.argv[1]=='decision':
        decision()
    elif sys.argv[1] in ('controls','preforce','guided','memo','ahead'):
        controls(sys.argv[1])
    else:
        raise SystemExit('Choose controls, preforce, guided, memo, ahead, or decision')
