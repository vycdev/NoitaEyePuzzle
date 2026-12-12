"""End-to-end qualification, including a separate shuffle null for each planted packet."""
from linked import *
from collections import defaultdict

def register(pairs):
    index=defaultdict(list)
    for i,menu in enumerate(pairs):
        for a,t in menu:
            for r in (False,True):
                z=tags(a,t,r)
                n=len(a)
                count=sum(h in z[:n] for h in z[n:])
                if count>=4: index[(n,partition(z))].append((i,count))
    return index

def quick(bodies,index,size):
    acc=defaultdict(dict)
    for j,b in enumerate(bodies):
        for n in (12,14):
            for x,y in ((1,1+n),(1,25),(25,25+n),(25,51)):
                g=b[x:x+n]+b[y:y+15]
                for i,c in index.get((n,partition(g)),()):
                    acc[i][j]=max(acc[i].get(j,0),c)
    scores=Counter((len(d),sum(d.values())) for d in acc.values())
    if len(acc)<size: scores[(0,0)]=size-len(acc)
    return scores

def fixture(r,lens,a,reset,x,y):
    # Independent generator alternating the two possible signs by swapping the bank.
    b=[]
    for n in lens:
        v=[66]
        while len(v)<n:
            t=r.randrange(83)
            if t!=v[-1]: v.append(t)
        b.append(v)
    bad=[[list(v) for v in b] for _ in range(2)]
    ids=r.sample(range(9),2)
    for p in ids:
        v=b[p]
        n=len(a)
        while True:
            signs=r.sample(range(83),83)
            initial={c:signs[2*i:2*i+2] for i,c in enumerate(sorted(set(a+T)))}
            def write(s,bank):
                out=[]
                for c in s:
                    out.append(bank[c][0])
                    bank[c]=bank[c][::-1]
                return out
            chart=initial.copy()
            v[x:x+n]=write(a,chart)
            v[y:y+15]=write(T,initial.copy() if reset else chart)
            wrong=v.copy()
            wrong[y+2]=initial['O'][1]
            assert wrong[y+2]!=v[y+2]
            other=v.copy()
            used=set(v[x:x+n])
            new=r.sample(sorted(set(range(83))-used),len(set(v[y:y+15])))
            change=dict(zip(sorted(set(v[y:y+15])),new))
            other[y:y+15]=[change[t] for t in v[y:y+15]]
            if all(all(i!=j for i,j in zip(u,u[1:])) for u in (v,wrong,other)): break
        bad[0][p]=wrong
        bad[1][p]=other
        k,e,li=spec(a,T,reset)
        for u in (v,wrong,other):
            g=u[x:x+n]+u[y:y+15]
            assert (matrix(g)==e)==(u is v)
            assert (matrix(g[n:])==matrix(k[n:]))==(u is not wrong)
            assert sum(t in g[:n] for t in g[n:])==(0 if u is other else len(li))
    return [b]+bad

def main():
    tic=time.monotonic()
    pool,_=pools()
    menus=[]
    for i in range(999):
        r=rng('K',i)
        a,b,t=[replacement(r,s,pool) for s in (A,B,T)]
        menus.append(((a,t),(b,t)))
    K=register(menus)
    obs=register([PAIRS])
    _,cuts,_=load()
    sizes=[98,102,117,101,136,123,118,119,113]
    rows=[]
    for h,(a,reset,ix,iy) in enumerate(product((A,B),(False,True),range(2),range(2))):
        x=[1,25][ix]
        y=[x+len(a),[25,51][ix]][iy]
        calls=[0,0,0]
        for j in range(24):
            case=24*h+j
            for arm,b in enumerate(fixture(rng('power',case),sizes,a,reset,x,y)):
                score,_=screen(b,cuts,PAIRS)
                assert quick(b,obs,1)=={score:1}
                row=[case,arm,*score]
                if score[0]>=2:
                    kn=quick(b,K,999)
                    nk=sum(v for k,v in kn.items() if k>=score)
                    nn=0
                    for i in range(999):
                        z=shuffled(b,rng(f'powerN-{case}',i))
                        q=quick(z,obs,1)
                        if i==0 or (0,0) not in q: assert q=={screen(z,cuts,PAIRS)[0]:1}
                        nn+=next(iter(q))>=score
                    small,large=sorted((nk+1,nn+1))
                    calls[arm]+=int(small<=25 and large<=50)
                    row.extend([nn,nk])
                rows.append(row)
        print(h,calls,time.monotonic()-tic,flush=True)
    (OUT/'power.json').write_text(json.dumps(dict(rows=rows,seconds=time.monotonic()-tic))+'\n')

if __name__=='__main__': main()
