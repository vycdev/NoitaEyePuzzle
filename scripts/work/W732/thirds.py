"""Thirds test, circular selector."""
from common import *
from random import Random
import sys
import controls
import graph
import eyes


def scan3(traces, direction, p=P,g=G,first=None,limit=None,cut=37):
    n=len(next(iter(traces.values())))
    first=first or (S if direction=='forward' else 1)
    limit=limit or p-1
    data=f'{p} {g} {pow(g,-1,p)} {first} {limit} {n} {cut} {len(traces)}\n'
    data+=''.join(k+' '+pack(ts)+'\n' for k,ts in traces.items())
    before=time.monotonic()
    head,*lines=command('thirds',[direction],data).splitlines()
    elapsed=time.monotonic()-before
    size,total,cpu=head.split()
    assert int(size)==limit and float(cpu)<1500
    if limit==p-1:
        assert int(total)==p*(p-1)//2
    table={}
    for line in lines:
        k,*rest=line.split()
        h=list(map(int,rest[:n+1]))
        extra=list(map(int,rest[n+1:]))
        assert len(extra)==len(h)==n+1 and sum(h)==limit and sum(h[:cut+1])==sum(extra)
        table[k]=dict(hist=h,minimum=next(i for i,v in enumerate(h) if v),
                      fallback=extra,unresolved=[sum(extra[:a+1]) for a in WIDTHS])
    assert list(table)==list(traces)
    return dict(direction=direction,covered=limit,total=int(total),cpu=float(cpu),wall=elapsed,table=table)


def sectors(row,p):
    return len({3*s//p for s in row})==3


def clash(x,y):
    if set(x)&set(y):
        return True
    pairs=sorted([(i,0) for i in x]+[(i,1) for i in y])
    return len(list(itertools.groupby(pairs,key=lambda p:p[1])))>=4


def scalar(traces,states,p,g,cut):
    out={}
    for k,ts in traces.items():
        h=[0]*(len(ts)+1)
        extra=h[:]
        for s in states:
            rows=draw_rows(ts,s,p,g)
            n=sum(sectors(r,p) for r in rows)
            h[n]+=1
            if n>cut:
                continue
            live={i for i,r in enumerate(rows) if r}
            incompatible={(i,j) for i,j in itertools.combinations(live,2) if clash(rows[i],rows[j])}
            while live:
                counts=Counter(x for pair in incompatible if live.issuperset(pair) for x in pair)
                x=min(live,key=lambda i:(counts[i],i))
                if counts[x]==len(live)-1:
                    break
                live.remove(x)
            extra[max(n,len(live))]+=1
        out[k]=dict(hist=h,minimum=next(i for i,v in enumerate(h) if v),fallback=extra,
                    unresolved=[sum(extra[:a+1]) for a in WIDTHS])
    return out


def checks():
    before=time.monotonic()
    rng=Random(732)
    counts=Counter()
    for x in itertools.product(range(3),repeat=9):
        a,b=([i+1 for i,v in enumerate(x) if v==c] for c in (1,2))
        if sectors(a,10) and sectors(b,10):
            assert clash(a,b)
            counts['three_each']+=1
        counts['assignments']+=1
    for p,g in [(5,2),(7,3),(11,2),(17,3),(31,3),(67,2),(257,3),(P,G)]:
        traces={str(i):clocks([[rng.randrange(7) for _ in range(i*2)] for _ in range(3)],7) for i in range(8)}
        traces.update(seam=[[i,64+i,128+i,255+i,256+i] for i in range(7)])
        for d,sign in [('forward',1),('reverse',-1)]:
            k=min(p-1,1027)
            states=tape(1,k,p,pow(g,sign,p))
            z=scan3(traces,d,p,g,1,k,7)
            assert z['table']==scalar(traces,states,p,g,7)
            counts['direct']+=k*len(traces)
    # Genuine circular weights using a hidden Park-Miller delay. Include
    # unequal pools and singleton advances, crossing the cycle seam.
    for alphabet,body in controls.books():
        for b,rule in RULES:
            delay=rng.choice([rng.randrange(P-1),P-42])
            first=S*pow(G,delay+1,P)%P
            stream=tape(first,max(LENS))
            remaining=list(range(82))
            rng.shuffle(remaining)
            pools={c:[remaining.pop()] for c in alphabet}
            for r in remaining:
                pools[rng.choice(alphabet[:-1])].append(r)
            rot={c:rng.randrange(P) for c in alphabet}
            weights={c:sorted(rng.sample(range(1,P),len(v)-1)) for c,v in pools.items()}
            deck=w.decks()[b]
            start=w.start_of(*rule)
            wires=[]
            packet=[]
            for i,n in enumerate(LENS):
                off=rng.randrange(len(body)-n)
                line=[]
                for t,c in enumerate(body[off:off+n+1-start]):
                    u=(stream[t]+rot[c])%P
                    y=pools[c][sum(x<=u for x in weights[c])]
                    line.append(y)
                packet.append(line)
                enc,arg=(w.enc_sd,start) if rule[0]=='SD' else (w.enc_machine,rule[1])
                wires.append(enc(deck,line,arg,[deck[74+i],66,5][:start]))
            replay(deck,rule,packet,wires)
            ts=clocks(packet)
            for d in ['forward','reverse']:
                z=scan3({'control':ts},d,first=first,limit=1)
                assert z['table']==scalar({'control':ts},[first],P,G,37)
                assert z['table']['control']['unresolved'][WIDTHS.index(len(alphabet))]==1
                counts['plant_checks']+=1
    save('thirds_controls.json',dict(counts=counts,wall=time.monotonic()-before))
    print(counts)


def main():
    mode=sys.argv[1]
    if mode=='controls':
        checks()
    elif mode=='compare':
        a,b=[json.loads((OUT/('thirds_'+k+'.json')).read_text()) for k in ('forward','reverse')]
        assert a['table']==b['table'] and a['covered']==b['covered']==P-1
        for k,r in a['table'].items():
            print(k,r['minimum'],sum(r['fallback']),r['unresolved'])
    else:
        assert json.loads((OUT/'thirds_controls.json').read_text())['counts']['plant_checks']==48
        info,traces,_=eyes.inputs()
        assert info==json.loads((OUT/'named.json').read_text())['inputs']
        z=scan3(traces,mode)
        save('thirds_'+mode+'.json',z)
        print(mode,z['cpu'],z['wall'])


if __name__=='__main__':
    main()
