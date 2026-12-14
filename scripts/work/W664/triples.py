"""Small certificate: fit three disjoint triples in a length-31 window."""
import json
from time import monotonic
from collections import Counter, defaultdict
from itertools import permutations, product, combinations
from weave import OUT, TEXT, WORDS, panels
from lattice import vectors


def demands():
    for a,b in product(permutations(WORDS[0]),permutations(WORDS[1])):
        x,y=''.join(a),''.join(b)
        for c in 'AO':
            assert x.count(c)==3 and c+c not in x and y.count(c)==1
        assert (x+y).count('S')==5
    hist=Counter()
    for f,mass in vectors(TEXT).items():
        h=Counter((x,(f>>j)&1) for j,x in enumerate(''.join(TEXT)))
        assert min(h[c,0] for c in 'AOS')>=3
        hist[tuple(sorted(h.values(),reverse=True))]+=mass
    assert sum(hist.values())==206253075
    frontier={d:mass for d,mass in hist.items()
              if not any(len(e)<=len(d) and e!=d and all(a<=b for a,b in zip(e,d)) for e in hist)}
    # All demand vectors sum to 31, so no strict dominance is possible.
    assert hist==frontier
    return hist


def match(capacity,d):
    rank={}
    def augment(i,seen):
        for r,v in capacity.items():
            if v>=d[i] and r not in seen:
                seen.add(r)
                if r not in rank or augment(rank[r],seen):
                    rank[r]=i
                    return True
        return False
    return all(augment(i,set()) for i in range(len(d)))


def scan(v,hist):
    out={}
    dist=Counter()
    for length in range(31,len(v)):
        for begin in range(1,len(v)-length+1):
            h=Counter(v[begin:begin+length])
            z=sorted(h.values(),reverse=True)
            triples=sum(c//3 for c in z)
            if length==31:
                dist[triples]+=1
                assert max(z)<=4
            if triples>=3:
                out.setdefault('triple',[length,begin])
            if z[2]>=3:
                out.setdefault('distinct',[length,begin])
                if 'full' not in out:
                    for d in hist:
                        if len(z)>=len(d) and all(a>=b for a,b in zip(z,d)):
                            out['full']=[length,begin,d]
                            break
        if 'full' in out:
            break
    # Rebuild from lists of occurrences, greedily take disjoint triples
    # per rank. This is optimal since a rank has no other constraints.
    pos=defaultdict(list)
    for i,x in enumerate(v[1:],1):
        pos[x].append(i)
    for begin in range(1,len(v)-30):
        marks=[]
        for x,idx in pos.items():
            rest=[i for i in idx if i>=begin]
            marks.extend((i,x) for i in rest[2::3])
        marks.sort()
        finish=[r for r,x in marks if r<begin+31]
        assert len(finish)==sum(v[begin:begin+31].count(r)//3 for r in pos)
        if len(marks)>=3:
            assert marks[2][0]-begin+1>=out['triple'][0]
        if len(set(x for r,x in marks))>=3:
            third=next(i for i in range(2,len(marks)) if len(set(x for r,x in marks[:i+1]))>=3)
            assert marks[third][0]-begin+1>=out['distinct'][0]
    for key in ('triple','distinct'):
        width,s=out[key]
        h=Counter(v[s:s+width])
        assert (sum(c//3 for c in h.values()) if key=='triple' else sum(c>=3 for c in h.values()))>=3
    # Matching is monotone under window extension. Checking every span
    # of one less than the threshold suffices to rule out shorter spans.
    if 'full' in out:
        width,s,d=out['full']
        assert match(Counter(v[s:s+width]),d)
        length=width-1
    else:
        length=len(v)-1
    for s in range(1,len(v)-length+1):
        h={x:sum(s<=j<s+length for j in idx) for x,idx in pos.items()}
        assert not any(match(h,d) for d in hist)
    out['counts']=dist
    return out


if __name__=='__main__':
    start=monotonic()
    hist=demands()
    out=dict(demand_vectors=len(hist),orders=36,panels={})
    print(len(hist))
    for n,v in panels().items():
        ans=scan(v,hist)
        print(n,ans,flush=True)
        out['panels'][n]=ans
    out['seconds']=monotonic()-start
    print(out['seconds'])
    (OUT/'triples.json').write_text(json.dumps(out,indent=2)+'\n')
