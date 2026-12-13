from draws import *
from support import discover
from collections import Counter
import time


def shuffle(row,rng):
    first={x:row.index(x,1) for x in set(row[1:])}
    slots=[i for i in range(25,len(row)) if first[row[i]]!=i]
    order=sorted([row[i] for i in slots],key=first.get,reverse=True)
    twin=row.copy()
    for x in order:
        i=rng.choice([j for j in slots if j>first[x]])
        slots.remove(i)
        twin[i]=x
    assert not slots and Counter(twin)==Counter(row) and twin[:25]==row[:25]
    assert all(twin.index(x,1)==i for x,i in first.items())
    return twin


def main():
    start=time.process_time()
    books,counts,replay=sources()
    data=[]
    for i,c in enumerate(generate(books,'development',False)):
        rng=rng_for('W638','discovery',i)
        a,b,h=c['key']
        for k in range(1,257):
            text=[shuffle(row,rng) for row in c['plain']]
            w=emit(text,c['key'])
            dw=hamming(c['wire'],w)
            dt=hamming(c['plain'],text)
            if min(dw,dt)>=199 and samples.full(w):break
        else:raise samples.Exhausted('discovery')
        packet_shape(w)
        assert audit.invert(w,c['key'])==text
        for u,v in zip(c['plain'],text):
            t,r=[],[]
            q=audit.scan(u[1:],a,b,False,t)
            z=audit.scan(v[1:],a,b,False,r)
            assert discover(q)==discover(z) and t[-1]==r[-1]
            for x in range(82):
                assert u[1:].count(x)*(1+(x+b)%9)==v[1:].count(x)*(1+(x+b)%9)
        out=running.solve(w,running.tables_for(counts))
        audit.verify(w,out,replay)
        print(i,dw,dt,out['winners'],out['best'],flush=True)
        if out['offer']:
            for row in out['offer']['text']:
                print(''.join(running.ABC[x] for x in row))
        data.append(dict(index=i,proposal=k,wire_change=dw,text_change=dt,out=out))
    write(OUT/'discovery.json',dict(cpu=time.process_time()-start,data=data))


if __name__=='__main__':main()
