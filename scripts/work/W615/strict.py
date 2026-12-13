"""Audit survivors using complete token equivalence, arbitrary skips."""
from collections import Counter
import json,time
import crib as c
from insertions import domains,compatible
from omit import words


def singles(t,y,selected,cut,bound):
    # All unplaced tokens are singletons. Any order of distinct ranks within
    # a gap works. Split gaps at the boundary. Bipartite matching to ranks.
    used={y[j] for j in selected.values()}
    spans={}
    for i in range(len(t)):
        if i in selected: continue
        lo=max([0 if i<cut else bound]+[v+1 for j,v in selected.items() if j<i])
        hi=min([bound if i<cut else len(y)]+[v for j,v in selected.items() if j>i])
        spans[i]=(lo,hi)
    matches={}
    def augment(i,seen):
        lo,hi=spans[i]
        for j in range(lo,hi):
            z=y[j]
            if z in used or z in seen: continue
            seen.add(z)
            if z not in matches or augment(matches[z][0],seen):
                matches[z]=(i,j)
                return True
        return False
    if not all(augment(i,set()) for i in spans): return
    result=dict(selected)
    for span in set(spans.values()):
        slots=sorted(i for i in spans if spans[i]==span)
        pos=sorted(j for i,j in matches.values() if spans[i]==span)
        result.update(zip(slots,pos))
    return [result[i] for i in range(len(t))]


def solve(t,y,cut=0,bound=0):
    d=domains(t,y)
    for v in d:
        d[v]=[p for p in d[v] if all((i<cut)==(i+j<bound) for i,j in p)]
    def walk(groups,selected):
        if not groups: return singles(t,y,selected,cut,bound)
        k=min(groups,key=lambda a:len(groups[a]))
        for p in groups[k]:
            z=y[sum(p[0])]
            opts={w:[q for q in groups[w] if y[sum(q[0])]!=z and compatible(p,q)]
                  for w in groups if w!=k}
            if all(opts.values()):
                ans=walk(opts,{**selected,**{i:i+j for i,j in p}})
                if ans: return ans
    ans=walk(d,{})
    if ans:
        assert len(t)==len(set(ans)) and sorted(ans)==ans
        assert all((i<cut)==(j<bound) for i,j in enumerate(ans))
        assert c.conflict(t,[y[j] for j in ans])[0]==len(t)
    return ans


def independent(t,y,cut=0,bound=0):
    # Fill occurrences directly between already chosen anchors, frequent
    # tokens first, every text index including singleton classes.
    order=[i for v,n in Counter(t).most_common() for i,w in enumerate(t) if w==v]
    fixed={}
    def visit(k):
        if k==len(t): return True
        i=order[k]
        lo=max([i if i<cut else i-cut+bound]+[v+i-j for j,v in fixed.items() if j<i])
        hi=min([bound-cut+i if i<cut else len(y)-len(t)+i]+[v+i-j for j,v in fixed.items() if j>i])
        for p in range(lo,hi+1):
            if any((t[i]==t[j])!=(y[p]==y[v]) for j,v in fixed.items()): continue
            if y[p:].count(y[p])<t[i:].count(t[i]): continue
            fixed[i]=p
            if visit(k+1): return True
            del fixed[i]
        return False
    return visit(0)


if __name__=='__main__':
    start=time.monotonic()
    d=json.loads((c.OUT/'omit_check.json').read_text())
    rows=dict(zip(c.NAMES,c.eyes()))
    a=''.join(c.A)
    out={}
    for key,entry in d.items():
        if key=='seconds': continue
        for j in entry['word']:
            b=list(words(int(key[-1])))[j]
            y=rows[key[:2]]
            name=key+'-'+str(j)
            positive=c.code(a+b)
            assert solve(a+b,positive,11,11) and independent(a+b,positive,11,11)
            hits=out[name]={}
            for h in ['B']+c.NAMES:
                if h=='B': args=(b,y)
                elif h==key[:2]: args=(a+b,y)
                else: args=(a+b,rows[h]+y,11,len(rows[h]))
                ans=solve(*args)
                assert bool(ans)==independent(*args)
                if ans: hits[h]=ans
            print(name,hits,flush=True)
    out['seconds']=time.monotonic()-start
    (c.OUT/'strict.json').write_text(json.dumps(out,indent=1)+'\n')
