from screen import *
from resolution import invert
import struct,subprocess

def multiplicity(x,y,F,G,a,b,c):
    sources=sum(t+1 in F and t+2 in F and x[t:t+3]==[a,b,c] for t in F)
    first=[t for t in G if t+1 in G and y[t:t+2]==[b,a]]
    second=[t for t in G if t+1 in G and y[t:t+2]==[c,b]]
    return sources*sum(abs(t-u)>1 for t in first for u in second)

def tiny_bank(p,F):
    def seq(v):
        return [list(z) for z in sorted(set(itertools.permutations(v))) if base.clean(z)]
    hist=Counter()
    multiples=Counter()
    for q in itertools.product(*map(seq,p)):
        for i,j in [(0,1),(1,0)]:
            for a,b,c in itertools.permutations(range(3)):
                n=multiplicity(q[i],q[j],F[i],F[j],a,b,c)
                if n:
                    hist[tuple(map(tuple,q))]+=1
                    multiples[n]+=1
    assert max(multiples)>1 and max(hist.values())>1
    return hist,multiples

def run(arm,n):
    small=arm=='tiny'
    p=[[0,1,2,0,1,2],[2,1,0,1,0]] if small else base.load()
    F=[range(len(v)) for v in p] if small else base.free
    data=[len(p),n,int(arm!='M')]
    for v,A in zip(p,F):data.extend([len(v),*v,len(A),*A])
    for i in range(n):
        data.extend(struct.unpack('>8I',hashlib.sha256(f'W616|power-{arm}|{i}'.encode()).digest()))
    proc=subprocess.run(['generated/work_W616/power'],input=' '.join(map(str,data)),text=True,
                        stdout=subprocess.PIPE,check=True)
    lines=proc.stdout.splitlines()
    assert len(lines)==n
    hist=Counter()
    scores=Counter()
    mult=Counter()
    tries=[]
    for line in lines:
        z=iter(map(int,line.split()))
        attempts,i,j,a,b,c,k=itertools.islice(z,7)
        q=[v[:] for v in p]
        for x,y,A in zip(q,p,F):
            for t in A:x[t]=next(z)
            assert sorted(x)==sorted(y) and base.clean(x)
        assert next(z,None) is None
        if arm!='M':
            assert len({a,b,c})==3 and (i+j)%2 and k>0
            assert k==multiplicity(q[i],q[j],F[i],F[j],a,b,c)
            mult[k]+=1
        if small:hist[tuple(map(tuple,q))]+=1
        else:
            h=check(q)
            if arm=='Q':assert (i,j,a,b,c,1) in h
            hist[sum(x[-1]>0 for x in h)]+=1
            scores[score(h)]+=1
        tries.append(attempts)
    report=dict(attempts=sum(tries),maxtry=max(tries),multiplicity=mult)
    if small:
        exact,ms=tiny_bank(p,F)
        denom=sum(exact.values())
        assert exact.keys()==hist.keys()
        def deviation(x):
            prob=exact[x]/denom
            return abs(hist[x]-n*prob)/math.sqrt(n*prob*(1-prob))
        z=max(map(deviation,hist))
        assert z<6
        report.update(support=len(hist),weights=Counter(exact.values()),mult=ms,z=z)
    else:
        report.update(R=hist,D=scores,lower=invert(n,hist[1]-1,.995),
                      calls=sum(x for d,x in scores.items() if d>=2))
    return report

def main():
    start=time.monotonic()
    report={}
    for arm in ['tiny','M','Q']:
        report[arm]=run(arm,20000 if arm=='tiny' else 9999)
        print(arm,report[arm],time.monotonic()-start,flush=True)
    def ceiling(m,q):return 1-q*max(0,1-.05/m)
    M,Q=report['M'],report['Q']
    report.update(bound=ceiling(M['lower'],Q['lower']),estimate=ceiling(M['R'][1]/9999,Q['R'][1]/9999))
    print(report['bound'],report['estimate'])
    save('power',report)
if __name__=='__main__':main()
