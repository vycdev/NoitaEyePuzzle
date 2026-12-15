"""Follow-up 4, common-column bounds with clocks relaxed."""
import ctypes as ct
from itertools import product, permutations
from common import GEN, S, IDS, source, save, rng
from practice import tiny, plants
from solve import Budget

I=ct.c_int
B=ct.c_char_p
compute=ct.CDLL(str(GEN/'joint.so')).joint
compute.restype=I
compute.argtypes=[I,I,B,B,B,B,ct.POINTER(I),I,B,B,I,ct.POINTER(ct.c_int64),ct.c_double,ct.POINTER(I),I]


def test(c,text,starts,obs,budget,threshold,near=None):
    out=(ct.c_int64*6)()
    begin=budget.elapsed()
    budget.check()
    cap=0 if near is None else 2000000
    pairs=(I*(2*cap))() if cap else None
    status=compute(c.A,len(c.Q[0]),bytes(v for row in c.Q for v in row),bytes(c.C),
                   bytes(v&255 for row in c.D for v in row),text,
                   (I*len(starts))(*starts),len(starts),*map(bytes,obs),
                   threshold,out,budget.limit-budget.elapsed(),pairs,cap)
    if status<0:
        raise TimeoutError('UNKNOWN joint',status)
    if near is not None:
        near.extend((starts[pairs[2*i]],starts[pairs[2*i+1]]) for i in range(status))
    row=dict(zip(('separate','shared','local','local_ties','assignment','ties'),out))
    row['cpu']=budget.elapsed()-begin
    return row


def verify(text,starts):
    g=rng('coupled')
    budget=Budget(100)
    total=0
    for n in (2,3,4,5):
        for i in range(12):
            c=tiny(g,n)
            book=bytes(g.choices(range(n),k=76))
            offsets=g.sample(range(13),5)
            obs=[[g.choice([q[g.choice(c.C)] for q in c.Q[:n]]) for _ in range(64)]for _ in range(2)]
            target=test(c,book,offsets,obs,budget,128)
            optimum=[]
            for a,b in product(offsets,repeat=2):
                counts=[[0]*n for _ in range(n)]
                for o,y in zip((a,b),obs):
                    for t,v in enumerate(y):
                        for j in range(n):
                            counts[book[o+t]][j]+=not any(q[c.C[j]]==v for q in c.Q[:n+(not t)])
                optimum.append(min(sum(row[j] for row,j in zip(counts,p)) for p in permutations(range(n))))
            assert min(optimum)==target['assignment'] and optimum.count(min(optimum))==target['ties']
            assert target['shared']==target['separate']==25
            total+=25
    for c,rep,_,xs,ys,_,_ in plants(text,starts,2,'joint'):
        pair=b''.join(xs)
        assert test(c,pair,[0,64],ys,budget,24)['assignment']==0
        changed=bytearray(pair)
        for t in g.sample(range(128),12):
            changed[t]=(changed[t]+g.randrange(1,30))%30
        assert test(c,bytes(changed),[0,64],ys,budget,24)['assignment']<=12
    return dict(tiny_pairs=total,plants=24,cpu=budget.elapsed())


if __name__=='__main__':
    text,starts=source()
    proof=verify(text,starts)
    print(proof,flush=True)
    tag,w,decks=list(S.packets())[-1]
    budget=Budget(520)
    rows=[]
    for cid in IDS:
        c=S.cell(cid,decks)
        ys,_=S.traces(c,w)
        row=test(c,text,starts,[ys[0][:64],ys[6][:64]],budget,24)
        rows.append(dict(row,cid=cid))
        print(cid,row,flush=True)
    save('joint',dict(rows=rows,controls=proof,cpu=budget.elapsed()))
