"""Independent witness replay. Fill required text indices between fixed anchors."""
import time,json,itertools
from collections import Counter
import crib as c
from insertions import chronological

def possible(t,y,subset):
    # Bound a candidate position directly by the nearest fixed slots.
    indices={v:[j for j,z in enumerate(t) if z==v] for v in subset}
    slots={-1:-1,len(t):len(y)}
    def rec(todo):
        if not todo: return True
        v=todo[0]
        ii=indices[v]
        def fill(k,label):
            if k==len(ii): return rec(todo[1:])
            i=ii[k]
            lo=max(j for j in slots if j<i)
            hi=min(j for j in slots if j>i)
            a=slots[lo]+i-lo
            b=slots[hi]+i-hi
            if label is None:
                choices=range(a,b+1)
            else:
                def copies():
                    j=a
                    while True:
                        try: j=y.index(label,j,b+1)
                        except ValueError: return
                        yield j
                        j+=1
                choices=copies()
            for j in choices:
                if label is None and y[j:].count(y[j])<len(ii): continue
                slots[i]=j
                if fill(k+1,y[j]): return True
                del slots[i]
            return False
        return fill(0,None)
    return rec(sorted(subset,key=lambda v:-len(indices[v])))


if __name__=='__main__':
    start=time.monotonic()
    rows=dict(zip(c.NAMES,c.eyes()))
    a,bs=c.texts()
    a=''.join(v for v,f in a)
    seam=json.loads((c.OUT/'seam.json').read_text())
    old=json.loads((c.OUT/'insertions.json').read_text())
    counts=Counter()
    for mode,b in zip(c.MODES,bs):
        b=''.join(v.lower() if f else v for v,f in b)
        for k,y in rows.items():
            for s in seam['common']:
                assert not possible(b,y,s)
            chars=sorted(v for v,n in Counter(b).items() if n>1)
            # Verify release lower and upper bounds, and shortest contradictions.
            info=old[mode][k]
            keep=len(chars)-info['free']
            assert any(possible(b,y,s) for s in itertools.combinations(chars,keep))
            assert not any(possible(b,y,s) for s in itertools.combinations(chars,keep+1))
            for n in range(1,len(info['shortest'][0])+1):
                bad={''.join(s) for s in itertools.combinations(chars,n) if not possible(b,y,s)}
                assert bad==(set(info['shortest']) if n==len(info['shortest'][0]) else set())
            counts['single']+=1
        t=a+b
        for u,v in itertools.permutations(rows,2):
            s=seam['pairs'][mode][u+v][0]
            y=rows[u]+rows[v]
            assert s and not possible(t,y,s)
            for letter in s:
                assert possible(t,y,s.replace(letter,''))
            counts['joint']+=1
            if time.monotonic()-start>600: raise TimeoutError
        print(mode,counts,flush=True)
    counts['seconds']=time.monotonic()-start
    (c.OUT/'check.json').write_text(json.dumps(counts,indent=1)+'\n')
