"""Follow-up 13, unequal-length gaps and a common column injection."""
from itertools import product
from common import GEN, source, save, S, W, IDS, rng
from practice import plants
from solve import Budget, match_or_prove
import ctypes as ct

I,U,B=ct.c_int,ct.c_uint32,ct.c_char_p
P,D=ct.POINTER(I),ct.POINTER(U)
lib=ct.CDLL(str(GEN/'shared_block.so'))
lib.list_blocks.argtypes=[I,I,B,I,P,I,B,B,B,B,I,P,D]
lib.list_blocks.restype=I
lib.common_sets.argtypes=[D,D,I,I,I,P]
lib.common_sets.restype=I
FULL=(1<<30)-1


def singles(c,text,starts,y,cap):
    limit=100000
    serial=(I*(limit*3))()
    masks=(U*(limit*30))()
    m=lib.list_blocks(len(y),cap,text,len(text),(I*len(starts))(*starts),len(starts),bytes(y),
                      bytes(v&255 for row in c.D for v in row),bytes(v for q in c.Q for v in q),
                      bytes(c.C),limit,serial,masks)
    assert m>=0
    legal=[sum(1<<j for j,col in enumerate(c.C) if any(q[col]==z for q in c.Q[:30+(not t)]))
           for t,z in enumerate(y)]
    dom=[]
    for h in range(m):
        i,k,delta=serial[h*3:h*3+3]
        e=cap-max(0,delta)
        d=[FULL]*30
        for t,r in enumerate(legal):
            if not k<=t<k+e:
                d[text[i+t+(delta if t>=k else 0)]]&=r
        assert d==masks[h*30:h*30+30]
        assert W.match({a:v for a,v in enumerate(d)if v!=FULL}) is not None
        dom.append(d)
    return masks,dom


def pair(c,text,starts,ys,cap):
    (ma,a),(mb,b)=[singles(c,text,starts,y,cap) for y in ys]
    limit=min(2000000,len(a)*len(b))
    result=(I*(2*limit))()
    m=lib.common_sets(ma,mb,len(a),len(b),limit,result)
    assert m>=0
    # Inverted index independent of the direct product. Every bit
    # represents a left excerpt with its own opening and closing pieces.
    width=(len(a)+7)//8
    pos=[[bytearray(width) for _ in range(30)]for _ in range(30)]
    for i,d in enumerate(a):
        for j,s in enumerate(d):
            for v in W.bits(s):
                pos[j][v][i//8]|=1<<(i%8)
    pos=[[int.from_bytes(v,'little')for v in row]for row in pos]
    back=set()
    for i,d in enumerate(b):
        ok=(1<<len(a))-1
        for j in sorted(range(30),key=lambda j:bin(d[j]).count('1')):
            subset=0
            for v in W.bits(d[j]):
                subset|=pos[j][v]
            ok&=subset
            if not ok:
                break
        for h in W.bits(ok):
            back.add((h,i))
    assert back==set(zip(result[:m*2:2],result[1:m*2:2]))
    total=0
    for i,j in back:
        d={k:p&q for k,(p,q) in enumerate(zip(a[i],b[j])) if p&q!=FULL}
        hit,hall=match_or_prove(d)
        if hall:
            assert len(set.union(*(set(W.bits(d[v]))for v in hall)))<len(hall)
        else:
            assert len(set(hit.values()))==len(d) and all(1<<v&d[u]for u,v in hit.items())
            total+=1
    return [len(a),len(b),m,total]


def exhaustive(c,text,starts,y,cap):
    masks=[sum(1<<j for j,v in enumerate(c.C) if any(q[v]==z for q in c.Q[:30+(not t)]))
           for t,z in enumerate(y)]
    out=[]
    for i in starts:
        for d,e in product(range(cap+1),repeat=2):
            if max(d,e)!=cap or i+len(y)+d-e>len(text):
                continue
            for k in range(len(y)-e+1):
                dom=[FULL]*30
                for t,m in enumerate(masks):
                    if not k<=t<k+e:
                        dom[text[i+t+(d-e if t>=k else 0)]]&=m
                if W.match({a:v for a,v in enumerate(dom)if v!=FULL}) is not None:
                    out.append(dom)
    return out


if __name__=='__main__':
    text,starts=source()
    g=rng('gaps')
    for c,rep,_,xs,ys,_,_ in plants(text,starts,1,'gaps'):
        sample=bytes(g.choices([0,5,8,15,29],k=16))
        obs=[y[:10]for y in ys]
        a,b=[exhaustive(c,sample,[0,3],y,2) for y in obs]
        rows=[{j:p&q for j,(p,q)in enumerate(zip(x,y))if p&q!=FULL}for x,y in product(a,b)]
        assert pair(c,sample,[0,3],obs,2)==[len(a),len(b),sum(all(d.values())for d in rows),
                                           sum(W.match(d) is not None for d in rows)]
        z=bytearray(b''.join(xs))
        for t in (10,78):
            z[t:t+5]=bytes(g.choices(range(30),k=5))
        assert pair(c,bytes(z),[0,64],ys,5)[-1]>=1
    print('controls pass',flush=True)
    b=Budget(240)
    w=S.L.eye_wires()
    rows=[]
    for cid in IDS:
        c=S.cell(cid)
        ys,_=S.traces(c,w)
        row=pair(c,text,starts,[ys[0][:64],ys[6][:64]],24)
        rows.append([cid,*row])
        print(cid,row,b.elapsed(),flush=True)
        b.check()
    save('shared_block',dict(rows=rows,small=12,practice=12,cpu=b.elapsed()))
