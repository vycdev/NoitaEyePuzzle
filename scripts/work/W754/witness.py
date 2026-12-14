"""Read-only replay of every long first failure. Standard library only."""
import csv
import hashlib
import json
from collections import Counter, defaultdict, deque
from functools import lru_cache
from itertools import combinations
from pathlib import Path
import re
import time
import unicodedata

G=Path("generated/work_W754")
OUT=Path("results/work/W754")
P=2147483647
A=16807

@lru_cache(None)
def source(lang):
    alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZ"+("ÅÄÖ" if lang=="FI" else "")
    name="english_pg5186" if lang=="EN" else "finnish_pg7000"
    raw=Path(f"data/reference_texts/kalevala_{name}.txt").read_text("utf8")
    s=unicodedata.normalize("NFC",raw).upper()
    s=" ".join("".join(c if c in alphabet else " " for c in s).split())
    return s,[m.start() for m in re.finditer(r"\b[A-ZÅÄÖ]+",s) if m.start()+80<=len(s)]

@lru_cache(None)
def zpair(deck,frame,mask):
    messages={"east1":[],"east4":[]}
    with open("data/derived/trigrams.csv",newline="") as stream:
        for record in csv.DictReader(stream):
            name=record["message"]
            if name in messages:
                a,b,c=map(int,record["digits_base5"])
                assert len(messages[name])==int(record["index"])
                messages[name].append(a*25+b*5+c)
    count={"D9":9,"D":82,"D1":83}[deck]
    def swap(draw,size):
        s=234899046*pow(A,draw,P)%P
        whole,frac=divmod((size-1)*s,P)
        return whole+(2*frac>P)
    cards=list(range(83))
    for j in range(count):
        k=swap(j+1,83-j)
        cards[82-j],cards[k]=cards[k],cards[82-j]
    st=int(frame[1:])
    stream=[]
    for msg in messages.values():
        values=[]
        for t in range(80):
            prior=cards[0] if t==0 and st==1 else msg[st+t-1]
            fresh=cards[:]
            fresh.remove(prior)
            y=fresh.index(msg[st+t])
            if mask=="R":
                z=(y-swap(count+t+1,82))%82
            else:
                q=list(range(82))
                for i in range(81,0,-1):
                    j=swap(count+t*81+82-i,i+1)
                    q[i],q[j]=q[j],q[i]
                z=q.index(y) if mask=="W" else q[y]
            values.append(z)
        stream.append(bytes(values))
    return stream

def rows(w,d):
    return [(("x",c),("h",w[t-d] if t>=d else "*")) for t,c in enumerate(w)]

def adj(edges):
    g=defaultdict(list)
    for i,(u,v) in enumerate(edges):
        g[u].append((i,v))
        g[v].append((i,u))
    return g

def prior_pass(edges,z):
    # Direct X+H propagation in each component and unrestricted rotations.
    g=adj(edges)
    seen=set()
    shapes=[]
    for root in g:
        if root in seen:continue
        pos={root:0}
        queue=[root]
        for u in queue:
            for i,v in g[u]:
                value=(z[i]-pos[u])%82
                if v not in pos:
                    pos[v]=value
                    queue.append(v)
                assert pos[v]==value
        seen.update(queue)
        xs=[t for v,t in pos.items() if v[0]=="x"]
        assert len(xs)==len(set(xs))
        shapes.append(xs)
    shapes.sort(key=len,reverse=True)
    def place(i,taken):
        if i==len(shapes):return True
        for k in range(82):
            opt={(v+k)%82 for v in shapes[i]}
            if not taken.intersection(opt) and place(i+1,taken|opt):return True
        return False
    assert place(0,set())

def path(g,start,end):
    seen={start}
    q=deque([(start,[])])
    while q:
        u,via=q.popleft()
        for i,v in g[u]:
            if v==end:return via+[i]
            if v not in seen:
                seen.add(v)
                q.append((v,via+[i]))

def witness(w,d,z,n,reason):
    edges=rows(w[:n+1],d)
    prior_pass(edges[:n],z)
    if reason==1:
        # The final edge joins vertices already in one component.
        x,h=edges[-1]
        ids=path(adj(edges[:n]),x,h)+[n]
    else:
        assert reason==2
        g=adj(edges)
        pairs=combinations([u for u in g if u[0]=="x"],2)
        paths=[path(g,u,v) for u,v in pairs]
        ids=min((q for q in paths if q and sum(z[i]*(-1)**j for j,i in enumerate(q))%82==0),key=lambda q:(len(q),q))
    residual=[z[i] for i in ids]
    delta=(sum(residual[::2])-sum(residual[1::2]))%82
    assert n in ids and len(ids)%2==0 and len(set(ids))==len(ids)
    score=Counter()
    for j,i in enumerate(ids):
        for u in edges[i]:score[u]+=1 if j%2==0 else -1
    rest=[(u,v) for u,v in score.items() if v]
    if reason==1:assert not rest and delta!=0
    else:assert all(u[0]=="x" for u,v in rest) and sorted(v for u,v in rest)==[-1,1] and delta==0
    return dict(kind="cycle" if reason==1 else "collision",times=ids,z=residual,delta=delta)

def main():
    start=time.perf_counter()
    meta=json.loads((OUT/"primary.json").read_bytes())
    logs=[(G/f"primary{mode}.bin").read_bytes() for mode in "AB"]
    assert logs[0]==logs[1] and all(hashlib.sha256(logs[0]).hexdigest()==r["output_sha256"] for r in meta["runs"])
    buf=logs[0]
    pos=0
    records=[]
    for key,cell in meta["cells"].items():
        lang,deck,frame,mask,delay=key.split("_")
        text,off=source(lang)
        d=int(delay)
        stream=zpair(deck,frame,mask)
        name="_".join((deck,frame,mask))
        assert hashlib.sha256(b"".join(stream)).hexdigest()==meta["traces"][name]
        for side,z in zip(("E1","E4"),stream):
            assert len(off)==cell[side]["n"]
            raw=buf[pos:pos+len(off)*2]
            pos+=len(raw)
            for m in re.finditer(rb"[\x28-\x40]",raw[::2]):
                j=m.start()
                n,reason=raw[2*j:2*j+2]
                i=off[j]
                proof=witness(text[i:i+80],d,z,n,reason)
                records.append(dict(language=lang,trace=name,side=side,d=d,offset=i,reached=n,**proof))
        assert cell["join"]["n"]==0
    assert pos==len(buf) and len(records)==31
    records.sort(key=lambda r:(-r["reached"],r["language"],r["trace"],r["side"],r["d"],r["offset"]))
    for kind in ("cycle","collision"):
        subset=[r for r in records if r["kind"]==kind]
        print(kind,len(subset),subset[:1])
    out=dict(certificates=records,cpu_s=time.process_time(),wall_s=time.perf_counter()-start)
    (OUT/"witness.json").write_text(json.dumps(out,separators=(",",":"))+"\n")

if __name__=="__main__":main()
