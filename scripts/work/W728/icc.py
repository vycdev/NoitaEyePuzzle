"""Coincidence bound over every origin. No spacing assumptions or text output."""
from collections import Counter
import itertools as it
import json
import random
from time import perf_counter
from concurrent.futures import ThreadPoolExecutor
import subprocess
import packing as p
from period import NAMES,ARMS,M,P,G


def run(reverse,packet,s,n):
    seed=s*pow(G,n+80,P)%P if reverse else s
    lines=[str(seed)+' '+str(n)]
    for rows in packet:
        parts=[''.join(map(str,p.bits(w))) for w in p.KEYS]+[' '.join(map(str,[len(r)]+r)) for r in rows]
        lines.extend(parts*(4 if reverse else 1))
    exe='reverse_icc' if reverse else 'origins_icc'
    r=subprocess.run([p.TEMP/exe],input='\n'.join(lines)+'\n',text=True,capture_output=True,check=True)
    data=[list(map(int,t.split())) for t in r.stdout.splitlines()]
    assert len(data)==16 and all(len(row)==2 for row in data)
    return data,float(r.stderr)


def compare(packet,s,n):
    with ThreadPoolExecutor(max_workers=2) as pool:
        (a,t),(b,u)=list(pool.map(lambda rev:run(rev,packet,s,n),[False,True]))
    assert a==b
    return a,[t,u]


def score(h):
    return sum(k*(k-1) for k in h.values())


def brute(data,s,n):
    ans=[[0,0] for _ in NAMES]
    for _ in range(n):
        q=p.q_at(s)[0]
        for j,(r,tab,low) in enumerate(it.product(data,[p.inverse(q),q],[0,1])):
            packet=[p.apply(y,tab) for y in r]
            h=Counter()
            erased=0
            for z in packet:
                a=p.unpack(z,low)
                if a is None:
                    break
                for i,x in enumerate(a):
                    if 81 in z[(3*i)//4:(3*i+2)//4+1]:
                        erased+=1
                    else:
                        h[x]+=1
            else:
                ans[j][0]+=1
                top=max(h.values(),default=0)
                ans[j][1]=max(ans[j][1],score(h)+erased*(erased-1+2*top))
        s=s*G%P
    return ans


def controls(wires):
    rng=random.Random(p.SEED)
    s=p.w.S0
    q=p.q_at(s)[0]
    special=[[81],[0,81],[81,81,81],[81,1,2],[3,81,5],[6,7,81],
             [0]*9,[3,81,81,8],[81]*5]
    packet=[[[q[c] for c in r] for r in special] for _ in ARMS]
    assert compare(packet,s,32)[0]==brute(packet,s,32)
    for lang,text in enumerate(p.books()):
        text=text.replace(' ','')
        for low in [False,True]:
            s=rng.randrange(1,P)
            q=p.q_at(s)[0]
            table=q if low!=lang else p.inverse(q)
            data=[]
            true_scores=[]
            for _,start in ARMS:
                h=Counter()
                r=[]
                for m in wires:
                    n=4*(len(m)-start)//3
                    i=rng.randrange(len(text)-n+1)
                    letters=text[i:i+n]
                    h.update(letters)
                    codes=p.pack([p.ALPHA[lang].index(c) for c in letters],low,[0])
                    # Variable spare, includes cases even when the value changes.
                    r.append([table[81 if rng.random()<.05 else c] for c in codes])
                true_scores.append(score(h))
                data.append(r)
            ans,_=compare(data,s,1)
            assert ans==brute(data,s,1)
            assert all(ans[4*i+2*(low==lang)+low][1]>=t for i,t in enumerate(true_scores))
    return dict(boundary_states=32,plants=16)


if __name__=='__main__':
    t=perf_counter()
    wires,decks,_=p.inputs()
    checks=controls(wires)
    print(checks,flush=True)
    packet=[p.ranks(decks[k],start,wires) for k,start in ARMS]
    _,pilot=compare(packet,1,1<<23)
    print('pilot cpu seconds',pilot,'projection',[s*256 for s in pilot],flush=True)
    assert max(pilot)*256<1550
    data,times=compare(packet,1,M)
    ref=json.loads((p.OUT/'cycle.json').read_text())
    for k,row in zip(NAMES,data):assert row[0]==ref['results'][k][-1]
    print(times,data,flush=True)
    p.save('icc.json',dict(controls=checks,pilot_cpu=pilot,states=M,cpu=times,
                           results=dict(zip(NAMES,data)),seconds=round(perf_counter()-t,3)))
