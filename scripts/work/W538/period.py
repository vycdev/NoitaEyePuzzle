"""Periodic iff screen. No decoding."""
import json,itertools,time
from collections import defaultdict,Counter
from screen import data,spans,NAMES,OUT,tags,PH,rng,prepare,canon
from homophones import D
P=135
divs=[sum(1<<(m-1) for m in range(1,P+1) if d%m==0) for d in range(P)]
ALL=(1<<P)-1

def ties(x):
    groups=defaultdict(list)
    for j,c in enumerate(x):
        for i in groups[c]:yield i,j
        groups[c].append(j)

def screen(x,y,clk,same):
    bad=0
    for i,j in same:
        if y[i]!=y[j]:bad|=divs[abs(clk[i]-clk[j])]
    if bad!=ALL:
        for i,j in ties(y):
            if x[i]!=x[j]:bad|=divs[abs(clk[i]-clk[j])]
    return ALL^bad

def check(x,y,clk,m):
    left={}
    right={}
    for i,(a,b,c) in enumerate(zip(x,y,clk)):
        r=c%m
        if left.setdefault((a,r),i)!=right.setdefault((b,r),i):return False
    return True

def controls(h):
    for k in range(24):
        g=rng('period',k)
        t='IV'[k%2]
        x,z=[tags(w,t) for w in PH[::1-2*(k//2%2)]]
        a=x+z
        gap=k%5
        clk=list(range(len(x)))+list(range(len(z))) if k//4%2 else list(range(len(x)))+list(range(len(x)+gap,len(a)+gap))
        m=2+k%6
        keys=list(zip(a,[c%m for c in clk]))
        u=g.sample([r for r in range(83) if r!=h],80)
        y=[u[i] for i in canon(keys)]
        def valid(v):return prepare.legal(v[:len(x)]+u[65:65+gap]+v[len(x):],h)
        assert valid(y)
        for i,j in ties(keys):
            z=y.copy()
            z[j]=u[74]
            if valid(z):break
        else:raise AssertionError
        for seq,truth in [(y,True),(z,False)]:
            assert bool(screen(a,seq,clk,list(ties(a)))&(1<<(m-1)))==check(a,seq,clk,m)==truth

def load_packets():
    with (D/'inputs.txt').open() as f:
        for _ in range(9+2+24):next(f)
        for _ in range(1999):
            yield [list(map(int,next(f).split())) for j in range(9)]
        assert not f.read()

def main():
    start=time.perf_counter()
    h,seqs,ends=data()
    controls(h)
    arms=defaultdict(list)
    for o,words in zip(['AB','BA'],[PH,PH[::-1]]):
        for i,e in enumerate(ends):
            for label,end in e.items():
                for t in 'VI':
                    x,z=[tags(s,t) for s in words]
                    ix=spans(len(x),len(z),end)
                    if ix is None:continue
                    for typ,clk in [('through',ix),('reset',list(range(len(x)))+list(range(len(z))))]:
                        arms[o].append((i,label,t,typ,ix,x+z,clk,list(ties(x+z))))
    rows=[]
    hist=defaultdict(Counter)
    obs={}
    for k,ps in enumerate(load_packets()):
        if not k:assert ps==seqs
        for o,group in arms.items():
            best=P+1
            for i,label,t,typ,ix,x,clk,same in group:
                y=[ps[i][j-1] for j in ix]
                good=screen(x,y,clk,same)
                m=(good&-good).bit_length() if good else P+1
                # Independently replay the whole table on E, all potential
                # improvements and each minimum witness on every null.
                if not k:
                    assert good==sum(1<<(r-1) for r in range(1,P+1) if check(x,y,clk,r))
                    fail={}
                    for j in range(len(x)):
                        for a in range(j):
                            if (x[a]==x[j])==(y[a]==y[j]):continue
                            d=abs(clk[j]-clk[a])
                            for r in range(1,P+1):
                                if d%r==0:fail.setdefault(r,[a,j])
                    assert len(fail)+bin(good).count('1')==P
                    rows.append(dict(order=o,name=NAMES[i],end=label,tag=t,clock=typ,minimum=m,fail=fail))
                else:
                    for r in range(1,min(m,best)):
                        assert not check(x,y,clk,r)
                    if m<best:assert check(x,y,clk,m)
                best=min(m,best)
            if not k:obs[o]=best
            else:hist[('N1' if k<=999 else 'row')+o][best]+=1
    tails={a:(1+sum(v for m,v in h.items() if m<=obs[a[-2:]]))/1000 for a,h in hist.items()}
    for o in obs:
        print(o,obs[o],[(r['name'],r['end'],r['tag'],r['clock']) for r in rows if r['order']==o and r['minimum']==obs[o]])
    print(hist,tails)
    duration=time.perf_counter()-start
    print(duration)
    (OUT/'period.json').write_text(json.dumps(dict(seconds=duration,obs=obs,hist=hist,tails=tails,rows=rows),separators=(',',':'))+'\n')
if __name__=='__main__':main()
