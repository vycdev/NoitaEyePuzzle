"""Development only. Force a 24-wire opening under separate bit and quotient delays."""
import paired
import time
import sys
from draws import *


def force(plain,key,size):
    (u,v),h=key
    x=plain[0][1:]
    out=[]
    repairs=0
    for b in plain:
        z=b[1:]
        donor={}
        for i in range(23):
            z[i-u]=(z[i-u]&~1)+(x[i-u]&1)
            z[i-v]=(z[i-v]&1)+(x[i-v]&~1)
            donor[(i-u)%len(z)]=x[i-u]
            donor[(i-v)%len(z)]=x[i-v]
        for j,y in enumerate(z):
            if y>=size:
                assert size==29 and y==29
                repairs+=1
                z[j]=donor[j]
        assert max(z)<size
        out.append([h]+z)
    return out,repairs


def splice(wire,key):
    (u,v),h=key
    rows=running.ranks(wire)
    for r in rows:
        r[:23]=rows[0][:23]
    result=[]
    for r in rows:
        for i in range(len(r)):
            a,b=(i+u)%len(r),(i+v)%len(r)
            if r[a]%2+2*(r[b]//2)==29:
                assert (a<23)!=(b<23)
                offset=i if i<23 else i-len(r)
                if a<23:
                    r[b]=r[b]%2+2*(rows[0][(offset+v)%len(rows[0])]//2)
                else:
                    r[a]=r[a]//2*2+rows[0][(offset+u)%len(rows[0])]%2
        y=wire[0][:24]
        for t,x in enumerate(r[23:],24):
            y.append(audit.CHART[y[-1]][(x+17*t)%82])
        result.append(y)
    return result


def test(arms,key,lang,tables,replay):
    (x,w),(_,copied)=arms
    y,repairs=force(x,key,running.PALETTES[lang])
    new=running.emit(y,key)
    assert new==splice(w,key)==audit.forward(y,key)
    assert all(b[:24]==w[0][:24] for b in new)
    assert audit.invert(new,key)==y
    record=dict(plaintext_shared=all(b[:24]==copied[0][:24] for b in copied),
                repairs=repairs,changes=hamming(x,y),full=samples.full(new))
    if not record['full']:
        return record
    o=running.solve(new,tables)
    assert not o.get('cap') and o['cpu']<=running.LIMIT
    audit.verify(new,o,replay)
    sel=o['offer']
    record.update(cpu=o['cpu'],distinct=o['distinct'],best=o['best'],seal=digest(dumps(o['winners'])))
    if sel:
        record.update(selected=sel['key'],errors=hamming(y,sel['text']))
    return record


def main(lang):
    start=time.process_time()
    books,counts,replay=sources()
    tables=running.tables_for(counts)
    for band in DEVELOPMENT:
        starts=samples.Starts(books[lang],band)
        rows=[]
        for c in read(OUT/f'paired_{lang}_{band.start}.json')['cases']:
            key,attempt,arms=paired.pair(starts,c['index'],lang)
            assert c['key']==key and c['attempt']==attempt
            rows.append(test(arms,key,lang,tables,replay))
            if len(rows)%32==0:
                print(lang,band.start,len(rows),time.process_time()-start,flush=True)
        write(OUT/f'opening_{lang}_{band.start}.json',dict(cases=rows,cpu=time.process_time()-start))
        start=time.process_time()


if __name__=='__main__':
    main(sys.argv[1])
