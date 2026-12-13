from hard import candidates,plant_hard
from main import permute
from common import *
from time import perf_counter

lib=c.CDLL(str(TMP/'near.dylib'))
lib.setbank.restype=lib.minima.restype=None

def priorities(books,r):
    rand=rng('priority',r)
    ret=[]
    for b in books:
        values=[]
        for run in b.runs:
            pr=list(range(len(run)))
            rand.shuffle(pr)
            values.extend(pr)
        ret.append(ints(values))
    return ret

def packet_set(books,base):
    head,eye,_=eyes()
    pools=[candidates(b,d[3]) for b,d in zip(books,base)]
    packets=[eye]
    for i in range(24):
        rand=rng('hard',i)
        h=i%2
        packets.append([plant_hard(books[h],p,z,head,rand)[1] for p,z in zip(pools[h],eye)])
        packets.append(permute(eye,head,rng('negative',i)))
    assert all(Counter(x)==Counter(y) for packet in packets for x,y in zip(packet,eye))
    nulls=[permute(eye,head,rng('N',r)) for r in range(199)]
    return packets,nulls

def run():
    start=perf_counter()
    books=[Book(verse(l)) for l in BOOKS]
    base=[b.windows() for b in books]
    packets,nulls=packet_set(books,base)
    lens=[ints(b.lengths) for b in books]
    tags=[list(map(ints,b.keys)) for b in books]
    # Store priorities in contiguous integer arrays, one per runo order.
    pr=[priorities(books,r) for r in range(199)]
    obs=[[[0]*9 for _ in range(4)] for _ in packets+nulls]
    sums=[[[0]*4 for _ in packets] for _ in pr]
    ref=json.loads((OUT/'repair.json').read_text())['results']
    for p,w in enumerate(W):
        rows=[[ints([x for i,j,f in b[-1][9*a+p] for x in (i,j)]) for a in range(2)] for b in base]
        for mode,group in enumerate([packets+nulls,packets]):
            lib.setbank(len(group),w,b''.join(z[p] for z in group))
            out=ints([0]*len(group))
            for r in range(199 if mode else 1):
                for h,b in enumerate(books):
                    for a in range(2):
                        v=rows[h][a]
                        lib.minima(b.n,lens[h],tags[h][a],pr[r][h] if mode else None,len(v)//2,v,out)
                        if mode:
                            for q,s in enumerate(out):sums[r][q][2*h+a]+=s
                        else:
                            for q,s in enumerate(out):obs[q][2*h+a][p]=s
                            assert out[0]==min(map(int,ref[18*h+9*a+p]['hist'][0]))
            print(p,mode,perf_counter()-start,flush=True)
    save('near_observed.json',obs)
    save('near_priorities.json',sums)
    table=[]
    for q,packet in enumerate(obs[:49]):
        cells=[]
        for t,vec in enumerate(packet):
            score=sum(vec)
            n=1+sum(sum(d[t])<=score for d in obs[49:])
            o=1+sum(row[q][t]<=score for row in sums)
            cells.append([score,n,o,False])
        for k,r in enumerate(sorted(cells,key=lambda x:max(x[1:3]))):
            if (4-k)*max(r[1:3])>10:break
            r[3]=True
        table.append(cells)
    save('near.json',dict(data=table,seconds=perf_counter()-start))
    print(table[0],[[sum(table[1+2*i][2*(i%2)+a][3] for i in range(24)) for a in range(2)],sum(any(r[3] for r in v) for v in table[2::2])])
if __name__=='__main__':run()
