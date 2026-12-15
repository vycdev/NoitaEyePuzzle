"""Follow-up 5. Whole-card tables plus an independent repeating word."""
import sys
import json
from itertools import product
from time import process_time, monotonic
from collections import Counter, defaultdict
from model834 import Packet, prepare, cell, compare, save, OUT, P, rng, bits
from slots import process, solve, synthetic, edges


def short(p,m,n,l,a,b,sec,limit):
    assert a=={e:bits(v) for e,v in b.items()}
    text=[f'{m} {n} {l} {sec} {limit}']
    for data in (a,b):
        groups=defaultdict(list)
        for (g,h,i),s in data.items():
            groups[g,h].append((i,s if data is a else bits(s)))
        text.append(str(len(groups)))
        for g,h in sorted(groups,reverse=data is b):
            rows=groups[g,h]
            text.append(f'{g} {h} {len(rows)} '+' '.join(f'{i} {v}' for i,v in rows))
    p.stdin.write('\n'.join(text)+'\n')
    p.stdin.flush()
    st,count,done,arms,nodes,checked,word,splits,used,*xs=p.stdout.readline().split()
    z=dict(status={'0':'no','1':'yes','-1':'cap'}[st],local=int(count),proved=int(done),branched=int(arms),
           nodes=int(nodes),replay=int(checked),word=int(word),splits=int(splits),cpu=float(used))
    if st=='0':
        assert nodes==checked and done==count
    if st!='1':
        return z,None
    word=list(map(int,xs))
    assert len(word)==l+2*n
    w,x,y=word[:l],word[l:l+n],word[l+n:]
    assert all((x[g]-y[h]+w[i])%m in support for (g,h,i),support in b.items())
    return z,(x,[(-a)%m for a in y],w)


def decision(p,d,l,sec,limit=2000000):
    m=d.c.A
    a,b=edges(d,83,l)
    if not all(a.values()):
        return dict(status='edge')
    if l<=5:
        z,wit=short(p,m,83,l,a,b,sec,limit)
    else:
        z,wit=solve(p,m,(83,83,l),a,b,sec,limit)
    if wit:
        x,y,w=wit
        h={(g,h):(x[d.B.index(g)]+y[d.B.index(h)])%m for _,_,(g,h),_ in d.raw}
        d.physical(min(d.reset),w,h,l)
    return z


def controls(s,t):
    r=rng('cards')
    counts=Counter()
    for m in (4,6):
        for l in (2,3):
            n=2
            keys=list(product(range(n),range(n),range(l)))
            # Full enumeration after assigning x[0] and w[0] zero.
            support=[[0]*m for e in keys]
            for i,point in enumerate(product(range(m),repeat=2*n+l-2)):
                x=(0,point[0])
                y=point[1:3]
                w=(0,)+point[3:]
                for j,(g,h,k) in enumerate(keys):
                    support[j][(x[g]-y[h]+w[k])%m]|=1<<i
            for _ in range(250):
                target=-1
                b={}
                for j,e in enumerate(keys):
                    b[e]=set(r.sample(range(m),r.randint(1,m-1)))
                    target&=sum(support[j][v] for v in b[e])
                a={e:bits(b[e]) for e in reversed(keys)}
                result,u=short(s,m,n,l,a,b,1,2000000)
                other,v=solve(t,m,(n,n,l),a,b,1)
                assert result['status']==other['status']!='cap' and (u is not None)==bool(target)
                counts[result['status']]+=1
            assert short(s,m,n,l,a,b,1,0)[0]['status']=='cap'
    rows=[]
    for cid in range(48):
        l=2+cid%11
        d=synthetic(cid,83,l,tag='cards')
        z=decision(s if l<=5 else t,d,l,1)
        assert z['status'] in ('yes','cap')
        rows.append([cid,l,z])
        print(cid,l,z['status'],z.get('splits'),flush=True)
    return dict(toy=counts,plants=rows)


def run(p,mode):
    start=process_time()
    w,_=prepare(True)
    long=mode.endswith('long')
    eyes=mode.startswith('eyes')
    previous=json.loads((OUT/'main.json').read_text())
    short_counts=json.loads((OUT/'counts.json').read_text())['eyes']
    admitted={(tag,cid) for tag,cid,_ in previous['comparisons']}
    admitted.update(('eyes',cid) for cid in P.IDS)
    if eyes:
        budget=440 if not long else 1000-json.loads((OUT/'cards_eyes.json').read_text())['cpu']
    else:
        budget=60 if not long else 140-json.loads((OUT/'cards_compare.json').read_text())['cpu']
    rows=[]
    total=0
    tally=Counter()
    packets={t:(v,perm) for t,v,perm in compare(w) if (t=='eyes')==eyes}
    for l in (range(6,13) if long else range(2,6)):
        tasks=[]
        for tag,(wires,perm) in packets.items():
            ids=[cid for cid in range(48) if (tag,cid) in admitted]
            for cid in ids if eyes or l<4 else ids[:1]:
                tasks.append((tag,cid))
        if eyes and not long:
            tasks.sort(key=lambda t:short_counts[str(t[1])][str(l)]['count'])
        for j,(tag,cid) in enumerate(tasks):
            wires,perm=packets[tag]
            d=Packet(cell(cid,perm),wires,perm)
            rem=budget-(process_time()-start+total)
            if rem<=1:
                z=dict(status='skipped')
            else:
                cap=(min(15,rem/(len(tasks)-j)) if long else 90) if eyes else (0.6 if long or l==5 else 0.1)
                z=decision(p,d,l,min(cap,rem-0.8))
            if eyes and not long and z['status'] in ('edge','no'):
                assert z.get('local',0)*d.c.A==short_counts[str(cid)][str(l)]['count']
            total+=z.get('cpu',0)
            rows.append([tag,cid,l,z])
            tally[z['status']]+=1
            if eyes:
                print(cid,l,z['status'],z.get('proved',0),z.get('splits',0),round(total,3),flush=True)
        print(l,tally,round(process_time()-start+total,3),flush=True)
    return dict(cpu=process_time()-start+total,rows=rows,tally=tally)


if __name__=='__main__':
    mode=sys.argv[1]
    wall=monotonic()
    if mode=='controls':
        prepare()
        with process('short') as s,process('strong') as t:
            out=controls(s,t)
    else:
        with process('strong' if mode.endswith('long') else 'short') as p:
            out=run(p,mode)
    save('cards_'+mode,dict(wall=monotonic()-wall,**out))
