"""Both spelling and padding free, shared v. Space is rank 26 for every literal alphabet."""
from concurrent.futures import ThreadPoolExecutor
import itertools
import random
from time import perf_counter
import subprocess
import packing as p
from period import NAMES,ARMS,M,P,G


def run(reverse,packet,s,n):
    seed=s*pow(G,n+80,P)%P if reverse else s
    lines=[str(seed)+' '+str(n)]
    for rows in packet:
        lines.extend(' '.join(map(str,[len(r)]+r)) for r in rows)
    exe='freespace_check' if reverse else 'freespace'
    r=subprocess.run([p.TEMP/exe],input='\n'.join(lines)+'\n',text=True,capture_output=True,check=True)
    data=[list(map(int,t.split())) for t in r.stdout.splitlines()]
    assert len(data)==16 and all(len(row)==5 for row in data)
    return data,float(r.stderr)


def compare(packet,s,n):
    with ThreadPoolExecutor(max_workers=2) as pool:
        (a,t),(b,u)=list(pool.map(lambda rev:run(rev,packet,s,n),[False,True]))
    assert a==b,(a,b)
    return a,[t,u]


def decode(packet,v,low):
    rows=[]
    for r in packet:
        trits=[z for c in r for z in p.trits(v if c==81 else c,4,low)]
        letters=bytes(p.value(trits[i:i+3],low) for i in range(0,len(trits)-2,3))
        rows.append(letters)
    return rows


def brute(packet,s,n):
    result=[[0]*5 for _ in NAMES]
    for j in range(n):
        q=p.q_at(s)[0]
        for i,(r,tab,low) in enumerate(itertools.product(packet,[p.inverse(q),q],[0,1])):
            codes=[p.apply(y,tab) for y in r]
            a=decode(codes,80,low)
            length=sum(map(len,a))
            stages=[0,0,0]
            for row,letters in zip(codes,a):
                for k in range(0,len(row),3):
                    g=letters[4*(k//3):4*(k//3)+4]
                    ends=(g[0]==26)+(len(g)==4 and g[-1]==26)
                    for stage in range(3): stages[stage]+=ends
                    if k+1==len(row): continue
                    v=min(80,row[k+1])
                    candidate=int(v>=72 or v%9==8)
                    hit=int(26 in g[1:3])
                    stages[0]+=candidate
                    stages[1]+=candidate if v==80 else hit
                    stages[2]+=hit
            for z,k in enumerate(stages):result[i][z]+=k*10>=length
            if stages[2]*10<length:continue
            outcomes=[]
            for dup in range(81):
                text=decode(codes,dup,low)
                sep=bytes([26])
                if any(sep*2 in z for z in text):continue
                if 10*sum(z.count(sep) for z in text)>=length:
                    outcomes.append(max(len(t) for z in text for t in z.split(sep)))
            result[i][3]+=bool(outcomes)
            result[i][4]+=any(n<=40 for n in outcomes)
        s=s*G%P
    return result


def controls(wires):
    assert all(p.alphabet(i,w)[26]==' ' for i in range(2) for w in p.KEYS)
    rng=random.Random(p.SEED)
    for lang,book in enumerate(p.books()):
        for low in (0,1):
            s=rng.randrange(1,P)
            q=p.q_at(s)[0]
            tab=q if low!=lang else p.inverse(q)
            packet=[]
            for arm,(k,start) in enumerate(ARMS):
                group=[]
                for m in wires:
                    L=len(m)-start
                    n=4*L//3
                    offset=rng.randrange(len(book)-n+1)
                    x=[p.ALPHA[lang].index(c) for c in book[offset:offset+n]]
                    if arm==1: x=[26]*n
                    if arm==2: x=[0]*n
                    if arm==3: x=[26 if i%4==0 else 0 for i in range(n)]
                    codes=p.pack(x,low,rng.choices([0,1],k=150),80 if arm!=3 else 78)
                    if L%3:
                        digits=p.trits(min(80,codes[-1]),4,low)
                        digits[-1]=2
                        codes[-1]=p.value(digits,low)
                    group.append(p.apply(codes,tab))
                packet.append(group)
            a,_=compare(packet,s,1)
            assert a==brute(packet,s,1)
            assert a[12+2*(low==lang)+low][-1]
    packet=[[[rng.randrange(82) for _ in range(rng.randrange(1,12))] for j in range(9)]
            for i in range(4)]
    assert compare(packet,1,24)[0]==brute(packet,1,24)
    return dict(plants=16,short_origins=24)


if __name__=='__main__':
    t=perf_counter()
    wires,decks,_=p.inputs()
    checks=controls(wires)
    print(checks,flush=True)
    packet=[p.ranks(decks[k],start,wires) for k,start in ARMS]
    ans,pilot=compare(packet,1,1<<23)
    print('pilot cpu seconds',pilot,'projection',[s*256 for s in pilot],flush=True)
    assert max(pilot)*256<1550
    data,times=compare(packet,1,M)
    print(times,data,flush=True)
    p.save('freespace.json',dict(controls=checks,pilot_cpu=pilot,states=M,cpu=times,
                                 results=dict(zip(NAMES,data)),seconds=round(perf_counter()-t,3)))
