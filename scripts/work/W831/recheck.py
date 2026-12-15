"""Independent audit of individual lost glyphs, without the interval cost.
Delete the input edges first, re-close and solve each geometry directly.
"""
from subsets import *

def variant(frame,raw):
    E=[edge for edge in d.edges(frame) if raw-frame not in edge]
    late=[edge for edge in E if edge[0]%160+frame>=33]
    implied=d.j.implied(late)
    ranges=[(i//160,i%160,k//160,k%160,n) for i,k,n in implied if not (i-k)%2]
    assert set(d.j.close(d.j.components(E)))==d.transitive(E)
    return E,tuple(ranges)

def decide(rows,raw):
    freq=0
    tested=0
    for cell in d.CELLS:
        stop,frame,inv=cell
        g=c.body(rows,frame)
        h=max(map(len,g))
        E,ranges=variant(frame,raw)
        bar=d.bar(rows,w.DECKS[stop],frame)
        data=pack(g,ranges,cell,bar)
        for rule in RULES:
            b=bins2(stop,h,rule)
            rec,codes=solve(data,b,rule[-1],2)
            freq+=rec['tables']
            tested+=1
            for code in codes:
                tr,_=calendar(decode(code,rule[-1]),b)
                z=d.undo(rows,cell,tr)
                assert holes.ok(z,ranges,set()) and not c.failures(z,bar)
                if d.check_slots(z,E,2):
                    return True,tested
    return False,tested

def run():
    t=time.process_time()
    start=time.monotonic()
    rows=preflight()
    claim=read('reverse_errors_eyes')['packets'][0]['coordinates']
    active=sorted(set(it.chain.from_iterable(d.j.EDGES)))
    coverage={}
    result=[]
    tests=0
    for raw in active:
        E,ranges=variant(1,raw)
        if ranges not in coverage:
            hit,tried=decide(rows,raw)
            tests+=tried
            coverage[ranges]=hit
        if coverage[ranges]:
            result.append(w.NAMES[raw//160]+'@'+str(raw%160))
        if time.process_time()-t>360:raise RuntimeError('audit cap')
    assert set(result)==set(claim)
    print(len(active),len(coverage),tests,len(result),time.process_time()-t)
    save('recheck',dict(raw=len(active),variants=len(coverage),rules=tests,positions=result,
                         cpu=time.process_time()-t,wall=time.monotonic()-start))

if __name__=='__main__':run()
