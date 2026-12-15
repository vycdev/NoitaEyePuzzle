"""Follow-up 12. Count intact pieces around one unprinted block."""
import ctypes as ct
from common import GEN, source, save, S, W, IDS, rng
from practice import plants
from solve import Budget

I=ct.c_int
B=ct.c_char_p
compute=ct.CDLL(str(GEN/'block.so')).gap
compute.argtypes=[I,I,B,I,ct.POINTER(I),I,B,B,B,B,ct.POINTER(ct.c_int64)]
compute.restype=None


def test(c,text,starts,y,cap):
    out=(ct.c_int64*3)()
    compute(len(y),cap,text,len(text),(I*len(starts))(*starts),len(starts),bytes(y),
            bytes(v&255 for row in c.D for v in row),
            bytes(v for row in c.Q for v in row),bytes(c.C),out)
    return list(out)


def exhaustive(c,text,starts,y,cap):
    masks=[sum(1<<j for j,v in enumerate(c.C) if any(q[v]==z for q in c.Q[:30+(not t)]))
           for t,z in enumerate(y)]
    costs=[]
    for i in starts:
        for d in range(cap+1):
            for e in range(cap+1):
                if i+len(y)+d-e>len(text):
                    continue
                for k in range(len(y)-e+1):
                    domain={}
                    for t,m in enumerate(masks):
                        if not k<=t<k+e:
                            j=text[i+t+(d-e if t>=k+e else 0)]
                            domain[j]=domain.get(j,m)&m
                    if W.match(domain) is not None:
                        costs.append((max(d,e),int(d==e)))
    b=min((k for k,_ in costs),default=cap+1)
    return [b,sum(k==b for k,_ in costs),sum(q for k,q in costs if k==b)]


def check(text,starts):
    g=rng('block')
    small=full=0
    for c,rep,_,xs,ys,_,_ in plants(text,starts,1,'block'):
        for i in range(10):
            x=bytes(g.choices([1,4,8,19,29],k=20))
            y=g.choices(range(82),k=10)
            assert test(c,x,[0,3,7],y,4)==exhaustive(c,x,[0,3,7],y,4)
            small+=1
        for d,e in [(0,6),(5,0),(3,7),(4,4)]:
            k=g.randint(0,64-e)
            z=xs[0][:k]+bytes(g.choices(range(30),k=d))+xs[0][k+e:]
            assert test(c,z,[0],ys[0],max(d,e))[0]<=max(d,e)
            full+=1
    return [small,full]


if __name__=='__main__':
    text,starts=source()
    proof=check(text,starts)
    print(proof,flush=True)
    w=S.L.eye_wires()
    b=Budget(240)
    rows=[]
    for cid in IDS:
        c=S.cell(cid)
        ys,_=S.traces(c,w)
        row=dict(cid=cid,panels=[test(c,text,starts,ys[h][:64],24) for h in (0,6)])
        rows.append(row)
        print(row,b.elapsed(),flush=True)
        b.check()
    save('block',dict(rows=rows,controls=proof,cpu=b.elapsed()))
