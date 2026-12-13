"""Follow-up D. Integrate every possible short ordered span of permutation units."""
from functools import lru_cache
import itertools
import json
import math
import time
import prose as p


def groups(cut,width):
    w,a,b = cut
    stop = b-(b-a)%width
    tags = [(word,k<a or k>=b) for k,word in enumerate(w)]
    out = ([tuple(tags[:a])] if a else [])
    out += [tuple(tags[k:k+width]) for k in range(a,stop,width)]
    out += [tuple(tags[stop:])] if stop<len(w) else []
    return out, a, a+(stop-a)//width


def build(book,tables):
    vocab = set()
    seen = set()
    for r in range(1,17):
        words = book[r].words
        vocab.update(words)
        seen.update(zip(words,words[1:]))

    @lru_cache(maxsize=200000)
    def edge(units):
        # Keep word indices distinct even if spellings coincide.
        tags = sum(units,())
        ids = [i for i,(w,_) in enumerate(tags) for _ in w]
        sizes = [sum(len(w) for w,f in unit) for unit in units]
        text = ''.join(w for w,_ in tags)
        for_i = []
        for i in range(max(0,len(text)-sizes[-1]-3),min(sizes[0],len(text)-3)):
            j,k = ids[i],ids[i+3]
            x,y = tags[j][0],tags[k][0]
            if tags[j][1] or tags[k][1]:
                h = 0
            elif k-j>1:
                h = 1
            elif (x,y) in seen:
                h = 2
            elif x in vocab and y in vocab:
                h = 3
            else:
                h = 4
            q = tuple(p.j.base.ranks(text[i:i+4]))
            d,a,b = [p.j.running.term(q,29,t['FI']) for t in tables]
            for_i.append((h,a-b,round(d*1e9)))
        return for_i
    return edge


def spans(units,a,b):
    # Outside ends may be anchored. Middle units total at most two letters.
    small = [k for k in range(a,b) if sum(len(w) for w,c in units[k])<=2]
    single = [k for k in small if len(units[k])==1 and len(units[k][0][0])==1]
    for mid in [()]+[(k,) for k in small]+list(itertools.permutations(single,2)):
        for i in range(b):
            if i in mid:
                continue
            for j in range(a,len(units)):
                if j==i or j in mid or (i<a and j==b):
                    continue
                yield (i,*mid,j)


def gain(cut,width,edge):
    units,a,b = groups(cut,width)
    m = b-a
    if m<4:
        return brute(cut,width,edge)
    # Use integer common denominator (m)_3 for exact D and term counts.
    den = math.perm(m,3)
    weights = [0,0,(m-1)*(m-2),m-2,1]
    v = [0]*15
    for span in spans(units,a,b):
        coeff = -weights[len(span)]
        if all(j==i+1 for i,j in zip(span,span[1:])):
            coeff += den
        for h,x,y in edge(tuple(units[i] for i in span)):
            v[h] += coeff*x
            v[5+h] += coeff*y
            v[10+h] += coeff
    assert sum(v[10:])==0
    return [x/den/(1e9 if 5<=i<10 else 1) for i,x in enumerate(v)]


def brute(cut,width,edge):
    units,a,b = groups(cut,width)
    def evaluate(order):
        v = [0]*15
        for i in range(len(order)):
            for j in range(i+2,min(len(order),i+4)+1):
                for h,x,y in edge(tuple(order[i:j])):
                    v[h] += x
                    v[5+h] += y
                    v[10+h] += 1
        return v
    intact = evaluate(units)
    vals = [evaluate(units[:a]+list(z)+units[b:]) for z in itertools.permutations(units[a:b])]
    return [(v-sum(t)/len(vals))/(1e9 if 5<=k<10 else 1)
            for k,(v,t) in enumerate(zip(intact,zip(*vals)))]


def small(edge):
    n = 0
    for w in [['A','I','T','T'],['JO','ON','JA','EI','ME'],['AA','A','EI','ON','N','ME']]:
        for l,r in itertools.product([[],['A']],[[],['IN']]):
            for width in [1,2]:
                inner = w if width==1 else w+['A','B','JA','ON','Y']
                c = (l+inner+r,len(l),len(l)+len(inner))
                assert max(abs(u-v) for u,v in zip(gain(c,width,edge),brute(c,width,edge)))<1e-10
                n += 1
    return n


def summarize(rows):
    results = []
    for z in (0,5):
        by = [row[z:z+5] for row in rows]
        totals = [sum(v) for v in by]
        outside = [sum(v[:2]+v[3:]) for v in by]
        results.append(dict(means=[math.fsum(v)/len(rows) for v in zip(*by)],
                            mean=math.fsum(totals)/len(rows),wins=sum(x>0 for x in totals),
                            outside=math.fsum(outside)/len(rows),wins_outside=sum(x>0 for x in outside)))
    return results


if __name__=='__main__':
    t = time.monotonic()
    v = p.source()
    edge = build(*p.train())
    checks = small(edge)
    report = []
    for width in (1,2):
        rows = []
        for starts,n,*_ in json.loads((p.OUT/'packets.json').read_text()):
            values = [gain(p.j.cut(v,x,k),width,edge) for x,k in zip(starts,p.L)]
            rows.append([math.fsum(col)/n for col in zip(*values)])
        report.append(summarize(rows))
        p.save('gain'+str(width),rows)
        print(width,report[-1],time.monotonic()-t,flush=True)
    p.save('decompose',dict(cells=report,exhaustive=checks,seconds=time.monotonic()-t))
