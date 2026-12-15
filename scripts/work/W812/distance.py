"""Follow-up 2. Lower bounds on source substitutions, no completion."""
from itertools import permutations
import time
import ctypes as ct
from common import GEN, IDS, S, source, save, rng
from practice import tiny, plants

I=ct.c_int
B=ct.c_char_p
compute=ct.CDLL(str(GEN/'distance.so')).distances
compute.restype=I
compute.argtypes=[I,I,B,B,B,B,I,B,ct.POINTER(I),I]


def distance(c,text,y,replay=True):
    data=(I*12)()
    forbidden=compute(c.A,len(c.Q[0]),bytes(v for row in c.Q for v in row),bytes(c.C),
                      bytes(v&255 for row in c.D for v in row),text,len(text),bytes(y[:64]),
                      data,int(replay))
    if forbidden>=0:
        return {'impossible':forbidden}
    ans={}
    for mode,k in [('all',0),('word',6)]:
        row=dict(zip(('shared_allowed','assignment','ties','offsets','assignments','empty'),
                     data[k:k+6]))
        if not replay:
            del row['empty']
        if replay:
            assert (row['shared_allowed']==0)==(row['empty']<row['offsets'])
        ans[mode]=row
    return ans


def controls(text,starts):
    g=rng('weights')
    checks=0
    for n in (2,3,4,5):
        for i in range(24):
            c=tiny(g,n)
            x=bytes(g.choices(range(n),k=76))
            y=[g.choice([q[g.choice(c.C)]for q in c.Q[:n]]) for t in range(64)]
            got=distance(c,x,y)
            for mode in ('all','word'):
                costs=[]
                for off in range(13):
                    if mode=='word' and off and x[off-1]!=n-1:
                        continue
                    a=[[0]*n for _ in range(n)]
                    for t,j in enumerate(x[off:off+64]):
                        for h in range(n):
                            a[j][h]+=all(q[c.C[h]]!=y[t] for q in c.Q[:n+int(t==0)])
                    costs.append(min(sum(row[v]for row,v in zip(a,p))for p in permutations(range(n))))
                assert got[mode]['assignment']==min(costs)
                assert got[mode]['ties']==costs.count(min(costs))
                checks+=1
    planted=0
    for c,rep,_,xs,ys,_,_ in plants(text,starts,1,'distance'):
        for x,y in zip(xs,ys):
            assert distance(c,x,y)['all']['assignment']==0
            x2=bytearray(x)
            for t in g.sample(range(64),6):
                x2[t]=(x2[t]+g.randrange(1,30))%30
            assert distance(c,bytes(x2),y)['all']['assignment']<=6
            planted+=1
    return [checks,planted]


def measure(tag,w,decks,variants,replay):
    rows=[]
    for cid in IDS:
        c=S.cell(cid,decks)
        ys,_=S.traces(c,w)
        if not ys:
            continue
        row=dict(packet=tag,cid=cid)
        for label,book in variants.items():
            row[label]=[distance(c,book,ys[p],replay) for p in (0,6)]
        rows.append(row)
    return rows


if __name__=='__main__':
    text,starts=source()
    print(controls(text,starts),flush=True)
    no=text.replace(bytes([29]),b'')
    variants=dict(normal=text,reverse=text[::-1],letters=no,back_letters=no[::-1])
    packets=list(S.packets())
    t=time.process_time()
    rows=measure(*packets[-1],variants,True)
    print('eyes',time.process_time()-t,flush=True)
    save('distance',dict(rows=rows,cpu=time.process_time()-t))
    t=time.process_time()
    comp=[]
    for pack in packets[:-1]:
        comp.extend(measure(*pack,dict(normal=text),False))
        dt=time.process_time()-t
        print(pack[0],dt,flush=True)
        assert dt<140
    save('distance_comparison',dict(rows=comp,cpu=time.process_time()-t))
