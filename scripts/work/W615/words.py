"""Word permutations and pivots. A retained space is one common token."""
from collections import defaultdict,Counter
import itertools as it,json,time
import crib as c


def boundary(words):
    assert all(len(w)>1 and all(a!=b for a,b in zip(w,w[1:])) for w in words)
    # state records used words, final character and number of inserted spaces.
    states={(0,'',0):{frozenset()}}
    for _ in words:
        nxt=defaultdict(set)
        for (used,last,n),options in states.items():
            for i,w in enumerate(words):
                if used>>i&1: continue
                for a,b in [(w[0],w[-1]),(w[-1],w[0])]:
                    for space in range(1+bool(last)):
                        extra={a} if a==last and not space else set()
                        nxt[used|1<<i,b,n+space].update(s|extra for s in options)
        states=nxt
    merged=defaultdict(set)
    for (_,_,n),s in states.items(): merged[n].update(s)
    return merged


def enumerate_flags(words):
    # Literal orders, orientations. For r spaces, at most len(words)-1-r
    # marked joins can remain. Keep one join for each desired flag first.
    best=0
    count=0
    for p in set(it.permutations(words)):
        for orient in it.product(*[(w,w[::-1]) for w in p]):
            d=len({x[-1] for x,y in zip(orient,orient[1:]) if x[-1]==y[0]})
            best=max(best,d)
            count+=1
    return [min(best,len(words)-1-n) for n in range(len(words))],count


def diversity(packet,fa,fb):
    whole=[]
    b_only=[]
    for n,opt in sorted(fb.items()):
        maxb=len(set(''.join(c.B)))+max(map(len,opt))+bool(n)
        d=min(len(set(v[i:i+32+n])) for v in packet for i in range(len(v)-31-n))
        b_only.append([n,maxb,d])
        for r,opts in sorted(fa.items()):
            maxall=len(set(''.join(c.A+c.B)))+max(len(a|b) for a in opts for b in opt)+bool(n+r)
            freq=defaultdict(Counter)
            for k,_,_,_,_,y in c.windows(packet,11+r,32+n):
                freq[k][len(set(y))]+=1
            whole.append([r,n,maxall,min(freq['same']),min(freq['split'])])
    return dict(B=b_only,full=whole)


def pivots(packet):
    line=''.join(c.A+c.B)
    out={}
    for cut in range(1,len(line)):
        sides=[]
        for s in (line[:cut],line[cut:]):
            counts=[]
            for w in (s,s[::-1]):
                t=c.flags(w)
                z=c.code(t)
                n=0
                for x in packet:
                    for j in range(len(x)-len(w)+1):
                        y=x[j:j+len(w)]
                        good=c.code(y)==z
                        assert good==(c.conflict(t,y)[0]==len(w))
                        n+=good
                counts.append(n)
            sides.append(counts)
        out[cut]=sides
    return out


if __name__=='__main__':
    start=time.monotonic()
    packet=c.eyes()
    fa,fb=boundary(c.A),boundary(c.B)
    result=diversity(packet,fa,fb)
    result['pivots']=pivots(packet)
    print(result['B'],result['full'],flush=True)
    print('surviving cuts',[k for k,(a,b) in result['pivots'].items() if any(a) and any(b)],flush=True)
    for k,w,f in [('a',c.A,fa),('b',c.B,fb)]:
        check,n=enumerate_flags(w)
        assert [max(map(len,f[i])) for i in range(len(w))]==check
        result[k]=dict(flags=check,trials=n)
    result['seconds']=time.monotonic()-start
    (c.OUT/'words.json').write_text(json.dumps(result,indent=1)+'\n')
