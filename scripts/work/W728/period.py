"""Aggregate full-period counts. Never emit fitted parameters or text."""
from concurrent.futures import ThreadPoolExecutor
from itertools import product
import math
import random
import subprocess
from time import perf_counter
import independent as v
import packing as p

P=2147483647
M=P-1
G=16807
ARMS=list(product(['D9','D'],[1,3]))
NAMES=[f'{deck}/c{start}/{direction}/{side}' for (deck,start),direction,side in
       product(ARMS,['Q','I'],['H','L'])]


def run(exe,packet,s,n):
    reverse=exe=='reverse'
    seed=s*pow(G,n+80,P)%P if reverse else s
    lines=[str(seed)+' '+str(n)]
    for rows in packet:
        parts=[''.join(map(str,p.bits(w))) for w in p.KEYS]+[' '.join(map(str,[len(r)]+r)) for r in rows]
        lines.extend(parts*(4 if reverse else 1))
    r=subprocess.run([p.TEMP/exe],input='\n'.join(lines)+'\n',text=True,capture_output=True,check=True)
    data=[list(map(int,t.split())) for t in r.stdout.splitlines()]
    assert len(data)==16 and all(len(row)==11 for row in data)
    return data,float(r.stderr)


def compare(packet,s,n):
    with ThreadPoolExecutor(max_workers=2) as pool:
        (a,t),(b,u)=list(pool.map(lambda exe:run(exe,packet,s,n),['origins','reverse']))
    assert a==b
    return a,[t,u]


def brute(packet,s,n):
    ref=[[0]*11 for i in NAMES]
    for _ in range(n):
        q,_=v.shuffle(82,s,81)
        items=product(packet,[p.inverse(q),q],[False,True])
        for i,(r,code,low) in enumerate(items):
            rows=[p.apply(row,code) for row in r]
            a=ref[i]
            for k,word in enumerate(p.KEYS):
                a[k]+=all(v.decode(z,low,word)[0] is None for z in rows)
            dec=list(v.decision(rows,low))
            total=sum(sum(b) for ok,b in dec if ok)
            a[8]+=total>0
            a[9]+=total
            a[10]+=any(ok for ok,_ in dec)
        s=s*G%P
    return ref


def controls(wires,decks,packet):
    f=[2,3,7,11,31,151,331]
    assert math.prod(f)*3==M
    assert all(not any(x%j==0 for j in range(2,math.isqrt(x)+1)) for x in f)
    assert pow(G,M,P)==1 and all(pow(G,M//k,P)!=1 for k in f)
    for s,n in [(1,3),(P-1,2)]+[(s,3) for s in p.STOPS.values()]:
        assert compare(packet,s,n)[0]==brute(packet,s,n)
    # Compatible arms: use each W709 bit schedule, then arbitrary v and arbitrary periods.
    books=p.books()
    rng=random.Random(p.SEED)
    for j in range(16):
        s=rng.randrange(1,P)
        q=p.q_at(s)[0]
        inv,low,lang=bool(j%2),bool((j//2)%2),(j//4)%2
        k=j%8
        cycle=p.bits(p.KEYS[k]) if j<8 else rng.choices([0,1],k=1+4*k)
        dup=0 if j<8 else rng.randrange(1,81)
        names=p.alphabet(lang,p.KEYS[k])
        plants=[]
        for name,start in ARMS:
            rows=[]
            for w in wires:
                length=4*(len(w)-start)//3
                i=rng.randrange(len(books[lang])-length+1)
                x=[names.index(c) for c in books[lang][i:i+length]]
                y=p.apply(p.pack(x,low,cycle,dup),p.inverse(q) if inv else q)
                printed=p.w.enc_sd(decks[name],y,start,w[:start])
                assert v.read_slots(decks[name],start,printed)==y
                rows.append(y)
            plants.append(rows)
        ans=compare(plants,s,1)[0]
        assert ans==brute(plants,s,1)
        assert all(ans[4*i+2*inv+low][k if j<8 else 8]==1 for i in range(4))
    return dict(raw_origins=14,positive_packets=64,factors=f+[3])


if __name__=='__main__':
    t=perf_counter()
    wires,decks,_=p.inputs()
    packet=[p.ranks(decks[k],start,wires) for k,start in ARMS]
    c=controls(wires,decks,packet)
    print(c,flush=True)
    a,sec=compare(packet,1,1<<22)
    print('pilot cpu seconds',sec,'projection',[s*512 for s in sec],flush=True)
    assert max(sec)*512<1550
    data,times=compare(packet,1,M)
    print(times,data,flush=True)
    p.save('cycle.json',dict(controls=c,pilot_cpu=sec,states=M,cpu=times,
                             results=dict(zip(NAMES,data)),seconds=round(perf_counter()-t,3)))
