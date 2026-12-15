"""Follow-up 7, later phases and a larger row set."""
import ctypes as ct
from common import GEN, source, save, S, IDS
from practice import plants
from solve import Budget

I=ct.c_int
B=ct.c_char_p
compute=ct.CDLL(str(GEN/'windows.so')).windows
compute.argtypes=[I,B,B,B,B,B,ct.POINTER(I)]
compute.restype=None


def scan(c,text,y):
    assert len(y)==64
    out=(I*196)()
    compute(len(text),text,bytes(y),bytes(v for row in c.Q for v in row),bytes(c.C),
            bytes(v&255 for row in c.D for v in row),out)
    assert sum(out[:65])==sum(out[65:130])==len(text)-63
    return dict(front=max(i for i,v in enumerate(out[:65]) if v),
                back=64-min(i for i,v in enumerate(out[65:130]) if v),
                word=max(i for i,v in enumerate(out[130:195])if v),
                visits=out[195],pass64=out[64])


if __name__=='__main__':
    text,starts=source()
    for c,rep,_,xs,ys,_,_ in plants(text,starts,1,'windows'):
        for x,y in zip(xs,ys):
            assert scan(c,x,y)['pass64']==1
    w=S.L.eye_wires()
    b=Budget(400)
    seen={}
    rows=[]
    for cid in IDS:
        c=S.cell(cid)
        ys,_=S.traces(c,w)
        for h in (0,6):
            scans=[]
            for t in range(len(ys[h])-63):
                key=c.Q,tuple(c.C),tuple(ys[h][t:t+64])
                if key not in seen:
                    seen[key]=scan(c,text,key[-1])
                scans.append(seen[key])
                b.check()
            rows.append(dict(cid=cid,panel=h,start=scans[0],count=len(scans),
                             max_front=max(s['front'] for s in scans),
                             max_back=max(s['back'] for s in scans),
                             pass64=sum(s['pass64']for s in scans)))
        print(cid,len(seen),b.elapsed(),flush=True)
    save('windows',dict(rows=rows,distinct=len(seen),cpu=b.elapsed()))
