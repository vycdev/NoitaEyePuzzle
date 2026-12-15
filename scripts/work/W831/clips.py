"""A schedule whose only inconsistency is an overlong final fragment."""
from model import *

def draw(b,q,r):
    for attempt in range(1,10001):
        tab=[r.randint(2,16) for _ in range(q)]
        tr,_=calendar(tab,b)
        seen=set()
        for u in sorted(set(tr)):
            k=b[u]
            if k in seen and tab[k]<len(b)-u<=16:
                return tab,tr,tr[:u]+[u]*(len(b)-u),u
            seen.add(k)
    raise RuntimeError

def run():
    t=time.process_time()
    start=time.monotonic()
    rows=preflight()
    out=[]
    for i,(lang,cell) in enumerate(it.product(('EN','FI'),d.CELLS)):
        stop,frame,inv=cell
        rule=RULES[(5*i+i//12)%12]
        q=rule[-1]
        r=rng('last',lang,*cell)
        texts,draws=w.packet(lang,frame,list(map(len,rows)),r)
        B=w.DECKS[stop]
        counts=Counter()
        z,key=pr.draw(texts,lang,B,frame,r,counts,True)
        pr.inverse_positions(texts,B,key,z)
        h=max(map(len,z))
        b=bins(stop,h,rule)
        tab,tr,over,u=draw(b,q,r)
        end=u+tab[b[u]]
        Q=c.masks(stop,inv,h)
        assert tr[:end]==over[:end] and tr[end]!=over[end]
        steps=list(Counter(over).items())
        known={}
        for s,length in steps[:-1]:
            assert known.setdefault(b[s],length)==length
        assert known[b[u]]<steps[-1][1] and u==steps[-1][0]
        versions=[]
        for path in (tr,over):
            g=w.print_cards(B,frame,z,83,[Q[s] for s in path])
            wire=[v[:frame]+row for v,row in zip(rows,g)]
            assert verify(wire,w.DECKS,cell,path,z,False)
            data=pack(g,d.runs(frame,2),cell,d.bar(wire,B,frame))
            a,x=solve(data,b,q,0)
            m,y=solve(data,bins2(stop,h,rule),q,2)
            assert x==y and a['tables']==m['tables']
            if path==tr:
                original=g
                assert partial(tab,b,tr) in x
            else:
                assert all(row[:end]==row2[:end] for row,row2 in zip(original,g))
                assert all(calendar(decode(code,q),b)[0]!=over for code in x)
            versions.append(a['tables'])
        out.append(dict(lang=lang,cell=cell,rule=name(rule),holds=versions,nominal=tab[b[u]],
                        observed=h-u,redrawn=counts))
    assert len(out)==24 and len({x['rule'] for x in out})==12
    print(len(out),sum(x['holds'][1]>0 for x in out),round(time.process_time()-t,3))
    save('clips',dict(cases=out,cpu=time.process_time()-t,wall=time.monotonic()-start))

if __name__=='__main__':run()
