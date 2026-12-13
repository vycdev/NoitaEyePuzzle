"""Reverse-function relaxation only."""
import time, json
from collections import Counter,defaultdict
from screen import inputs,menu,null,shuffle,OUT,plants


def valid(xs,t):
    for p,x in enumerate(xs):
        for i in range(1,len(x)-len(t)+1):
            d = {}
            for j,c in enumerate(t):
                if d.setdefault(x[i+j],c)!=c:
                    break
            else:
                yield p,i,x[i:i+len(t)],d


def compatible(xs,a,b,h):
    if h:
        for p,i,x,d in valid(xs,a+b[h:]):
            yield (p,i,p,i+len(a)-h),x,d
    else:
        left = list(valid(xs,a))
        right = list(valid(xs,b))
        for p,i,x,d in left:
            for q,j,y,e in right:
                if p!=q and all(d.get(k,e[k])==e[k] for k in d.keys() & e.keys()):
                    yield (p,i,q,j),x+y,d|e


def count(xs,arms,check=False):
    hits = []
    for key,a,b,h in arms:
        t = a+b[h:]
        for coord,x,d in compatible(xs,a,b,h):
            if check:
                assert all(x[i]!=x[j] or t[i]==t[j] for j in range(len(x)) for i in range(j))
            m = 7+int('_' in a)
            aligned = 0 if h else sum(u==v for u,v in zip(x[len(a)-m:len(a)],x[len(a):]))
            repeated = [i for i,c in enumerate(x[-7:]) if c in x[:-7]]
            hits.append(dict(arm=key,at=coord,ranks=len(d),capacity=max(Counter(d.values()).values()),
                             aligned=aligned,predicted=repeated,informative=bool((h or aligned) and len(repeated)>=4)))
    return hits


def main():
    start = time.monotonic()
    xs = inputs()
    packets = []
    plants(xs,packets)
    for y,(key,at,_) in zip(packets,json.loads((OUT/'screen.json').read_text())['plants']):
        assert any(z['arm']==key and list(z['at'])==at and z['informative'] for z in count(y,menu(),True))
    eye = count(xs,menu(),True)
    print(eye,flush=True)
    results = dict(eye=eye)
    for arm in ['N','text']:
        hist = Counter()
        scores = Counter()
        for i in range(1,1000):
            hits = count(null(xs,i),menu()) if arm=='N' else count(xs,menu(*shuffle(i)))
            hist[len(hits)] += 1
            scores[sum(z['informative'] for z in hits)] += 1
        results[arm] = dict(totals=hist,informative=scores,
                            atLeastEye=sum(v for k,v in hist.items() if k>=len(eye)))
    results['elapsed'] = time.monotonic()-start
    print(results)
    (OUT/'homophones.json').write_text(json.dumps(results,indent=2)+'\n')


if __name__ == '__main__':
    main()
