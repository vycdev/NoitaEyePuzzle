"""Follow-ups 8 and 9. Two edits or arbitrary omitted spaces, separate."""
import ctypes as ct
from common import GEN, source, save, S, IDS, W, rng, wire
from practice import plants
from solve import Budget

I=ct.c_int
B=ct.c_char_p
compute=ct.CDLL(str(GEN/'alignment.so')).alignments
compute.argtypes=[I,I,B,I,ct.POINTER(I),B,B,B,B,ct.POINTER(ct.c_int64)]
compute.restype=None


def scan(c,text,starts,y):
    result=(ct.c_int64*16)()
    compute(len(y),len(text),text,len(starts),(I*len(starts))(*starts),bytes(y),
            bytes(v&255 for row in c.D for v in row),
            bytes(v for row in c.Q for v in row),bytes(c.C),result)
    return [result[i:i+4] for i in range(0,16,4)]


def simple(c,x,y):
    legal=[{v for v,col in enumerate(c.C) if any(q[col]==z for q in c.Q)}for z in y]
    out=[[0]*4 for _ in range(4)]
    def emit(seq,kind):
        d={}
        for a,cols in zip(seq,legal):
            if a is not None:
                d[a]=d.get(a,cols)&cols
        if all(d.values()):
            found=W.match({j:sum(1<<v for v in values) for j,values in d.items()}) is not None
            out[kind][0]+=1
            out[kind][1 if found else 2]+=1
            out[kind][3]|=int(found)
    def visit(i,prefix,k):
        if len(prefix)==len(y):
            emit(prefix,k)
            return
        if i<len(x):
            visit(i+1,prefix+[x[i]],k)
            if k==3 and x[i]==29:
                visit(i+1,prefix,k)
            if k<2:
                visit(i+1,prefix+[None],k+1)
                visit(i+1,prefix,k+1)
        if k<2:
            visit(i,prefix+[None],k+1)
    visit(0,[],0)
    visit(0,[],3)
    return out


def checks(text,starts):
    g=rng('align')
    small=full=0
    for c,rep,_,xs,ys,_,key in plants(text,starts,1,'align'):
        for i in range(8):
            x=bytes(g.choices([0,5,8,14,20,29],k=g.randrange(6,13)))
            y=g.choices(range(82),k=g.randrange(6,10))
            assert scan(c,x,[0],y)==simple(c,x,y)
            small+=1
        x=xs[0]
        for z in [x[:5]+bytes([8])+x[5:],x[:12]+x[13:],
                  x[:10]+bytes([19])+x[11:],x[:6]+bytes([5])+x[6:31]+x[32:]]:
            result=scan(c,z,[0],ys[0])
            assert any(r[1] for r in result[:3])
            full+=1
        a=g.randrange(len(text)-130)
        source_window=text[a:a+130]
        z=bytes(j for j in source_window if j!=29 or g.randrange(2))[:64]
        assert len(z)==64
        r,p,s,k=key
        w=wire(c,z,r,p,s,k,[50,66,5][:c.frame])
        y=S.L.trace(c,w)
        assert scan(c,source_window,[0],y)[3][1]>0
        full+=1
    return [small,full]


if __name__=='__main__':
    text,starts=source()
    proof=checks(text,starts)
    print(proof,flush=True)
    offsets=[i for i in range(len(text)-61)if not i or text[i-1]==29]
    assert set(starts)<=set(offsets)
    w=S.L.eye_wires()
    b=Budget(460)
    rows=[]
    for cid in IDS:
        c=S.cell(cid)
        ys,_=S.traces(c,w)
        for h in (0,6):
            result=scan(c,text,offsets,ys[h][:64])
            rows.append(dict(cid=cid,panel=h,paths=result))
            print(cid,h,b.elapsed(),result,flush=True)
            b.check()
    save('alignment',dict(rows=rows,controls=proof,cpu=b.elapsed(),starts=len(offsets)))
