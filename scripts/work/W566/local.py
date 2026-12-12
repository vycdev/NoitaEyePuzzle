"""One-passage alternative. All window choices repeated in every replicate."""
from fractions import Fraction
from math import comb
from bisect import bisect_left
from main import (P, L, FREE, Counter, Panel, OUT, json, time, eyes, save, rng,
                  legal, parameters, design, emit, itertools)

def blocks(wires):
    found=[]
    for j,(w,f) in enumerate(zip(wires,FREE)):
        c=Counter(w)
        low={i for i in f if c[w[i]]<=3}
        if sum(c[w[i]]==1 for i in f)>=6:
            found.extend((j,i) for i in f if all(t in low for t in range(i,i+6)))
    return found

def draw(i):
    r=rng('local-source',i)
    texts,par=parameters(['EN','FI'][i%2])
    for trial in range(10000):
        words,banks=design(r,texts[14:],'scaled',par)
        wires=[emit(r,w,b) for w,b in zip(words,banks)]
        if len(set(b''.join(wires)))==83 and blocks(wires):
            break
    else: raise RuntimeError('source cap')
    r=rng('local-plant',i)
    j,start=r.choice(blocks(wires))
    pos,neg=[],[]
    for h,(w,f) in enumerate(zip(wires,FREE)):
        pan=Panel(w,f,True)
        if j==h:
            segment=range(start,start+6)
            rest=[t for t in pan.move if t not in segment]
            ones=[x for x in map(w.__getitem__,pan.move) if pan.mark[x]]
            other=[w[t] for t in pan.move if not pan.mark[w[t]]]
            for _ in range(100000):
                b=bytearray(w)
                r.shuffle(ones)
                b[start:start+6]=bytes(ones[:6])
                pool=other+ones[6:]
                r.shuffle(pool)
                for t,x in zip(rest,pool): b[t]=x
                if legal(b): break
            else: raise RuntimeError('plant cap')
            pan.check(b)
            assert all(b.count(x)==1 for x in b[start:start+6])
            pos.append(bytes(b))
        else:
            pos.append(pan.draw(r))
        neg.append(pan.draw(r))
    return pos,neg,(j,start),trial+1

class Scan:
    def __init__(self,j,w):
        self.j=j
        self.f=f=FREE[j]
        self.mark=Panel(w,f,False).mark
        self.windows=[(d,i) for d in range(2,25) for i in f if i+d<=len(w) and
                      all(k in f for k in range(i,i+d))]
        n=len(f)
        m=sum(self.mark[w[t]] for t in f)
        self.table={}
        self.ends={a:max(b for b in f if all(k in f for k in range(a,b+1))) for a in f}
        for d in range(2,min(n,24)+1):
            value=0
            for k in range(min(m,d),-1,-1):
                value+=comb(m,k)*comb(n-m,d-k)
                p=Fraction(value,comb(n,d))
                # Equivalent drawing of m marks from n fixed positions
                assert p==Fraction(sum(comb(d,x)*comb(n-d,m-x)
                                  for x in range(k,min(m,d)+1)),comb(n,m))
                self.table[d,k]=p

    def direct(self,w):
        s=[0]+list(itertools.accumulate(w.translate(self.mark)))
        return min((self.table[d,s[i+d]-s[i]],self.j,d,i,s[i+d]-s[i]) for d,i in self.windows)

    def sparse(self,w):
        points=[i for i in self.f if self.mark[w[i]]]
        best=(Fraction(1),self.j,1000,1000,0)
        longest=0
        for a,x in enumerate(points):
            for b in range(a,len(points)):
                y=points[b]
                if y>=x+24 or y>self.ends[x]: break
                d=y-x+1
                k=b-a+1
                if d==k: longest=max(longest,k)
                if d>=2:
                    best=min(best,(self.table[d,k],self.j,d,x,k))
        # One mark may win, endpoints need not both be marked at width two.
        for d,i in self.windows:
            if d>2: break
            k=self.mark[w[i]]+self.mark[w[i+1]]
            best=min(best,(self.table[d,k],self.j,d,i,k))
        return best,longest

def screen(wires,tag,i,n):
    scans=[Scan(j,w) for j,w in enumerate(wires)]
    best=min(s.direct(w) for s,w in zip(scans,wires))
    assert best==min(s.sparse(w)[0] for s,w in zip(scans,wires))
    out=dict(best=[str(best[0]),*best[1:]],windows=sum(len(s.windows) for s in scans))
    for arm in ['N','low']:
        r=rng(tag+'-'+arm,i)
        scores=[Fraction(1)]*n
        runs=[0]*n
        for j,(w,s) in enumerate(zip(wires,scans)):
            pan=Panel(w,FREE[j],arm=='low')
            for k in range(n):
                b=pan.draw(r)
                value,length=s.sparse(b)
                if k<3 or tag=='local-eye':
                    assert value==s.direct(b)
                scores[k]=min(scores[k],value[0])
                runs[k]=max(runs[k],length)
        out[arm]=dict(p=(1+sum(v<=best[0] for v in scores))/(n+1),
                      longest=dict(sorted(Counter(runs).items())),
                      ties=scores.count(best[0]))
    out['call']=max(out[arm]['p'] for arm in ['N','low'])<=.0125
    return out

if __name__=='__main__':
    t=time.perf_counter()
    trials=[]
    for i in range(24):
        pos,neg,loc,attempts=draw(i)
        a,b=screen(pos,'local-pos',i,199),screen(neg,'local-neg',i,199)
        trials.append(dict(pos=a,neg=b,loc=loc,attempts=attempts))
        print(i,loc,a['best'],a['call'],b['call'],flush=True)
    calls=[sum(d[tag]['call'] for d in trials) for tag in ('pos','neg')]
    save('local_controls',dict(trials=trials,calls=calls,seconds=time.perf_counter()-t))
    if calls[0]>=18 and calls[1]<=2:
        t=time.perf_counter()
        out=screen(eyes(),'local-eye',0,999)
        primary=json.loads((OUT/'eye.json').read_text())
        four=sorted((d[a]['p'],name+a) for d,name in [(primary,'pooled-'),(out,'local-')] for a in ['N','low'])
        out['holm4']={name:min(1,max((4-k)*four[k][0] for k in range(h+1))) for h,(_,name) in enumerate(four)}
        out['seconds']=time.perf_counter()-t
        save('local',out)
        print(out)
