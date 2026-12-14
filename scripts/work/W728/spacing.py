"""No naming. Bound single-symbol support and spacing over all shuffle origins."""
from concurrent.futures import ThreadPoolExecutor
import json
import random
from time import perf_counter
import subprocess
import itertools
import packing as p
import independent as v
from period import P,M,G,NAMES,ARMS


def run(reverse,packet,s,n):
    seed=s*pow(G,n+80,P)%P if reverse else s
    lines=[str(seed)+' '+str(n)]
    for rows in packet:
        parts=[''.join(map(str,p.bits(w))) for w in p.KEYS]+[' '.join(map(str,[len(r)]+r)) for r in rows]
        lines.extend(parts*(4 if reverse else 1))
    exe='reverse_space' if reverse else 'origins_space'
    r=subprocess.run([p.TEMP/exe],input='\n'.join(lines)+'\n',text=True,capture_output=True,check=True)
    data=[list(map(int,t.split())) for t in r.stdout.splitlines()]
    assert len(data)==16 and all(len(row)==7 for row in data)
    return data,float(r.stderr)


def compare(packet,s,n):
    with ThreadPoolExecutor(max_workers=2) as pool:
        (a,t),(b,u)=list(pool.map(lambda rev:run(rev,packet,s,n),[False,True]))
    assert a==b
    return a,[t,u]


def brute(data,s,n):
    ref=[[0,0,10000,0,0,10000,0] for _ in NAMES]
    for _ in range(n):
        q=p.q_at(s)[0]
        for j,(r,tab,low) in enumerate(itertools.product(data,[p.inverse(q),q],[0,1])):
            out=ref[j]
            rows=[p.apply(y,tab) for y in r]
            state=[False]*2
            admitted=False
            for dup in range(81):
                letters=[p.unpack(z,low,dup) for z in rows]
                if None in letters: continue
                admitted=True
                texts=[bytes(a) for a in letters]
                length=sum(map(len,texts))
                for i in range(27):
                    sep=bytes([i])
                    count=sum(z.count(sep) for z in texts)
                    gap=max(len(part) for z in texts for part in z.split(sep))
                    banned=any(2*sep in z for z in texts)
                    for k in range(2-int(banned)):
                        off=1+3*k
                        out[off]=max(out[off],count)
                        out[off+1]=min(out[off+1],gap)
                        state[k]|=(10*count>=length and gap<=40)
            out[0]+=admitted
            out[3]+=state[0]
            out[6]+=state[1]
        s=s*G%P
    return ref


def controls(wires):
    rng=random.Random(p.SEED)
    s=p.w.S0
    q=p.q_at(s)[0]
    special=[[81],[0,81],[81,81,81],[81,1,2],[3,81,5],[6,7,81],
             [0]*9,[3,81,81,8],[81]*5]
    simple=[[[q[c] for c in r] for r in special] for _ in ARMS]
    assert compare(simple,s,4)[0]==brute(simple,s,4)
    laws=p.books()
    tests=0
    maxword=[max(map(len,s.split())) for s in laws]
    for lang,low in itertools.product(range(2),repeat=2):
        s=rng.randrange(1,P)
        q=v.shuffle(82,s,81)[0]
        table=q if low!=lang else p.inverse(q)
        text=laws[lang]
        packet=[]
        for k,start in ARMS:
            src=[]
            for w in wires:
                length=4*(len(w)-start)//3
                i=rng.randrange(len(text)-length+1)
                src.append(text[i:i+length])
            abc=rng.sample(p.ALPHA[lang],27)
            ranks=[[abc.index(c) for c in z] for z in src]
            dup=rng.randrange(81)
            rows=[p.apply(p.pack(r,low,rng.choices([0,1],k=150),dup),table) for r in ranks]
            packet.append(rows)
        got,_=compare(packet,s,1)
        assert got==brute(packet,s,1)
        assert all(got[4*i+2*(low==lang)+low][5]<=maxword[lang] for i in range(4))
        tests+=4
    return dict(boundary_states=4,plants=tests,maxword=maxword)


if __name__=='__main__':
    t=perf_counter()
    wires,decks,_=p.inputs()
    packet=[p.ranks(decks[k],start,wires) for k,start in ARMS]
    checks=controls(wires)
    print(checks,flush=True)
    _,pilot=compare(packet,1,1<<23)
    print('pilot seconds',pilot,'projection',[s*256 for s in pilot],flush=True)
    assert max(pilot)*256<1550
    data,times=compare(packet,1,M)
    ref=json.loads((p.OUT/'cycle.json').read_text())
    for k,row in zip(NAMES,data):
        assert row[0]==ref['results'][k][-1]
        print(k,row)
    print(times)
    p.save('spacing.json',dict(controls=checks,pilot_cpu=pilot,states=M,cpu=times,
                               results=dict(zip(NAMES,data)),seconds=round(perf_counter()-t,3)))
