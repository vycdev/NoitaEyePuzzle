"""Supplied-tape exception lower bounds. Report numbers, no settings."""
from contextlib import contextmanager
import subprocess
from itertools import product
from time import process_time,monotonic
import model as M
from model import B,L,I,IDS,rng,D
from practice import plant

@contextmanager
def process():
    with subprocess.Popen([str(M.GEN/'count')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as p:
        try:
            yield p
        finally:
            p.stdin.close()
            assert p.wait()==0


def count(proc,n,m,obs):
    lines=[f'{n} {m} {len(obs)}']+['%d %d %d %d'%o for o in obs]
    proc.stdin.write('\n'.join(lines)+'\n')
    proc.stdin.flush()
    a,b,t,*s=proc.stdout.readline().split()
    return int(a),int(b),float(t),list(map(int,s))


def tiny(proc):
    r=rng('tiny_changes')
    two=0
    for i in range(500):
        n,m=2,3
        obs=[(p,83 if not t else r.randrange(3),t,r.randrange(1<<(m+int(not t))))
             for p in range(n) for t in range(6)]
        a,b,_,s=count(proc,n,m,obs)
        truth=1000
        subsets=set()
        parity=[1000]*(1<<n)
        for z in product(range(m+1),range(m),range(m),range(m)):
            bad=[(p,t) for p,g,t,x in obs if not (x>>z[(g+1)%84])&1]
            truth=min(truth,len(bad))
            for j in range(1<<n):
                parity[j]=min(parity[j],sum(((j>>p)&1)==t%2 for p,t in bad))
                if j and not any((j>>p)&1 for p,t in bad):
                    subsets.add(j)
        assert truth==a and max(parity)==b and sorted(subsets)==s
        if a==2 and b==1:
            two+=1
    # Full observation at t=0, one changed interior glyph. Both
    # incident row tests impossible, one position hits both.
    assert count(proc,1,3,[(0,83,0,15),(0,1,1,0),(0,2,2,0)])[:2]==(2,1)
    return two


def measure(proc,c,w):
    obs=[]
    ys=[]
    table=[[r for r in range(30) if c.D[r][y]>=0] for y in range(82)]
    ranksets=[set(row[col] for col in c.C) for row in c.Q]
    for p,msg in enumerate(w):
        f=c.frame
        g0=c.B[0] if f==1 else msg[2]
        seq=B.index_seq(c.B,msg[f:],g0)
        ys.append(seq)
        for t,y in enumerate(seq):
            i=f+t
            g=msg[i-1] if t else g0
            deck=list(c.B)
            deck.remove(g)
            rank=deck.index(msg[i])
            if t:
                mask=D.bits((r-c.tape[t])%30 for r in table[y])
                assert mask==sum(1<<h for h in range(30) if rank in ranksets[(h+c.tape[t])%30])
            else:
                mask=D.bits(r for r in range(31) if c.D[r][y]>=0)
                assert mask==sum(1<<r for r,row in enumerate(ranksets) if rank in row)
            obs.append((p,g if t else 83,t,mask))
    a,b,cpu,s=count(proc,len(w),30,obs)
    # A largest subset covers all of its own subsets, but check
    # every reported positive individually.
    for subset in s:
        allowed=[(1<<30)-1]*83+[(1<<31)-1]
        for p,g,t,bits in obs:
            if (subset>>p)&1:
                allowed[g]&=bits
        labels=[next(D.members(x)) for x in allowed]
        ps=list(D.members(subset))
        M.replay(c,[w[p] for p in ps],[ys[p] for p in ps],labels[-1],labels[:-1],c.tape)
    best=max([bin(j).count('1') for j in s]+[0])
    return dict(cid=c.cid,exceptions=a,disjoint=b,bound=max((a+1)//2,b),
                maximum=best,subsets=len(s),cpu=cpu)


def controls(proc):
    report={'tiny':500,'paired':tiny(proc),'plants':[]}
    for cid in IDS:
        for mode in ('literal','supplied'):
            c,w,js,r,H,k=plant(cid,mode)
            # Every panel is known legal, so use the true setting for
            # all subset replays on the all-clean controls.
            M.replay(c,w,[L.trace(c,msg) for msg in w],r,H,k,js)
            random=rng('scatter',cid,mode)
            for n in (0,15,125):
                v=[row[:] for row in w]
                for p,i in random.sample([(p,i) for p,row in enumerate(w) for i in range(c.frame+1,len(row))],n):
                    v[p][i]=random.choice(sorted(set(range(83))-set(v[p][i-1:i+2])))
                if n:
                    stats=measure(proc,c,v)
                    assert stats['bound']<=n
                else:
                    # For a clean packet a simultaneous witness covers
                    # every subset. Check the same counts explicitly.
                    obs=[]
                    for p,row in enumerate(v):
                        for t,y in enumerate(L.trace(c,row)):
                            g=row[t+c.frame-1] if t else 83
                            mask=D.bits((a-k[t])%30 if t else a
                                        for a in range(30+int(not t)) if c.D[a][y]>=0)
                            obs.append((p,g,t,mask))
                    a,b,_,s=count(proc,9,30,obs)
                    assert (a,b,len(s))==(0,0,511)
                    stats=dict(bound=0)
                report['plants'].append([cid,mode,n,stats['bound']])
    return report


if __name__=='__main__':
    M.prepare()
    t,w=process_time(),monotonic()
    with process() as proc:
        result=dict(controls=controls(proc),packets={})
        print('controls done',flush=True)
        for name,packet,decks in M.packets(M.prepare(True)):
            if name in ('R0','eyes'):
                a=process_time()
                cost=0
            rows=[]
            for cid in IDS:
                c=I.cell(cid,decks)
                if c.frame==1 and packet[0][1]==c.B[0]:
                    rows.append(dict(cid=cid,forbidden=True))
                    continue
                stats=measure(proc,c,packet)
                cost+=stats['cpu']
                rows.append(stats)
            result['packets'][name]=rows
            elapsed=cost+process_time()-a
            result['eyes' if name=='eyes' else 'nulls']=elapsed
            assert elapsed<45
        print(result['packets']['eyes'])
    result.update(wall=monotonic()-w,python=process_time()-t)
    M.save('distance',result)
