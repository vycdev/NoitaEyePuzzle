"""Fresh replication, using only W461 synthetic detector outputs for ranking."""
from common import *
from evaluate import bootstrap
from seal import rank

def interior(raw):
    edges=s.ties([[i,x+8,j,y+8,n-16] for i,x,j,y,n in raw])
    # Compute the product even for queries absent from the eroded graph.
    adj=defaultdict(set)
    for e in edges:
        adj[e[:2]].add(e[2:])
        adj[e[2:]].add(e[:2])
    q=s.ties(margin(raw))
    result={e:len({k for k,t in adj[e[:2]]&adj[e[2:]]}) for e in q}
    bits=defaultdict(int)
    for i,x,j,y in edges:
        bits[i,x,j]|=1<<y
        bits[j,y,i]|=1<<x
    for i,x,j,y in q:
        assert result[i,x,j,y]==sum(bool(bits[i,x,k]&bits[j,y,k])
                                    for k in range(9) if k!=i and k!=j)
    return result

def record(c,master,raw):
    packet=rank(c,raw,master,'plant')
    other=interior(raw)
    groups=defaultdict(list)
    keep=set()
    for st,*row in packet['rows']:
        e=tuple(row[:4])
        groups[st].append(e)
        if row[-2]: keep.add(e)
    choice,_=pick(groups,other,keep,'interior',master)
    for r in packet['rows']:
        e=tuple(r[1:5])
        r.extend([other[e],int(e in choice)])
        assert r[-2]<=r[5]
    return packet

def generate():
    start=time.monotonic()
    books=[book(lang) for lang in ('EN','FI')]
    det=s.Detector(WORK)
    alt=distance_detector()
    out=[]
    for i in range(1200):
        if time.monotonic()-start>1200: break
        master=BASE+1000+i
        _,_,arms=s.twins(books[i%2],master)
        c=arms[0][0]
        raw=list(map(list,det(c)))
        assert alt(c)==raw
        out.append(record(c,master,raw))
        if (i+1)%200==0: print('sealed inputs ready',i+1,time.monotonic()-start,flush=True)
    seal=save(WORK/'rep.json',out)
    summary=dict(rank=seal,n=len(out),seconds=time.monotonic()-start)
    save(OUT/'rep_seal.json',summary)
    print(summary,flush=True)

if __name__=='__main__': generate()
