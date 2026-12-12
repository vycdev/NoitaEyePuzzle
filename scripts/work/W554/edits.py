"""One-edit census with an analytic tag oracle and literal replay."""
from collections import Counter,defaultdict
import time
from draws import *


def dist(a,b):
    return sum(x!=y for x,y in zip(a,b))


def main():
    start = time.process_time()
    books = samples.load_books()
    cases = generate(books,'development',False)
    grouped = defaultdict(Counter)
    examples = {}
    count = replayed = 0
    for i,c in enumerate(cases):
        step,h = c['key']
        freq = Counter(sum(c['wire'],[]))
        for j,(b,p) in enumerate(zip(c['wire'],c['plain'])):
            old = list(running.route(b,step))
            row = running.ranks([b])[0]
            assert running.restore(row,b,step)==p[1:]
            for t in range(1,len(b)):
                if freq[b[t]]<2:
                    continue
                m = len(b)-t-1
                survivors = sorted(old[t:])
                offsets = [survivors.index(x) for x in old[t:]]
                g = grouped[m]
                for z in range(83):
                    if z in b[t-1:t+2]:
                        continue
                    w = b[:]
                    w[t] = z
                    d = z-b[t]
                    shift = m>0 and d%m!=0
                    tags = list(running.route(w,step))
                    assert tags==old[:t]+[survivors[(x+d)%m] for x in offsets]
                    assert dist(old,tags)==m*shift
                    r = running.ranks([w])[0]
                    assert row[:t-1]==r[:t-1] and row[t-1]!=r[t-1] and row[t+1:]==r[t+1:]
                    actual,perm = [h]+[None]*len(row),p[:]
                    for tag,x,y in zip(tags,r,row):
                        actual[tag+1] = x
                        perm[tag+1] = y
                    a = dist(actual,p)
                    u = dist(row,r)
                    v = dist(perm,p)
                    assert abs(a-v)<=u<=2
                    count += 1
                    g.update(n=1,rank=u,route=v,total=a,tags=m*shift,
                             aligned=int(not shift),within=int(a<=20),
                             shifted_within=int(shift and a<=20),one=int(a==1))
                    check = count%257==0
                    for name,sign in [('max',1),('min',-1)]:
                        if name not in examples or a*sign>examples[name]['errors']*sign:
                            examples[name] = dict(case=i,body=j,t=t,z=z,errors=a)
                            check = True
                    if check:
                        assert audit.invert([w],c['key'])==[actual]
                        assert audit.forward([actual],c['key'])==[w]
                        replayed += 1
    write(OUT/'edits.json',dict(cpu=time.process_time()-start,examples=examples,
        n=count,replayed=replayed,by_remaining={str(k):v for k,v in grouped.items()}))


if __name__=='__main__':
    main()
