"""Successive in-place shuffles, lazy allocation, or immediate row refill."""
from collections import Counter
import csv
from functools import lru_cache
import random
import time
import trial as t
import scatter

I = t.I


def programs():
    for k in t.programs():
        if k.selector!='label' or k.evolve!='static':
            continue
        orders=[k.order]
        if k.order=='number':
            orders+=['lazy']+(['framed'] if k.init=='frame' else [])
        for order in orders:
            for setup in ('fresh','cumulative'):
                for policy in ('static','square','replace','shuffle'):
                    yield k._replace(order=order,evolve=policy),setup


@lru_cache(None)
def tables(stop):
    # 83 initial rows at most and one extra draw-block per payload event.
    s=scatter.state(stop)
    gather=[]
    dest=[]
    for block in range(83+136):
        q,s=t.w675.fy(s,I[1:])
        gather.append(bytes([0])+q)
        index=list(I)
        for i in range(2,83):
            j=1+scatter.draw(stop+81*block+83-i,i-1)
            index[i],index[j]=index[j],index[i]
        dest.append(bytes(index))
        assert scatter.inverse(dest[-1])==gather[-1]
    assert tuple(gather[:83])==t.materials(stop)[1]
    return gather,dest


def apply(a,b):
    return b.translate(a.ljust(256,b'\xff'))


def physical(k,setup,frame,events,encrypt):
    fresh=tables(k.stop)[0]
    d=t.materials(k.stop)[0]
    deck=list(t.init_deck(d,k.init,frame))
    cursor=0
    q=I
    book={}
    def allocate(g):
        nonlocal cursor,q
        q=apply(q,fresh[cursor]) if setup=='cumulative' else fresh[cursor]
        cursor+=1
        book[g]=q
    if k.order!='lazy':
        for g in dict(number=I,deck=d,framed=deck)[k.order]:
            allocate(g)
    out=bytearray()
    for e in events:
        r=e if encrypt else deck.index(e)
        if not r:
            break
        g=deck[r]
        out.append(g if encrypt else r)
        if g not in book:
            allocate(g)
        row=book[g]
        if k.move=='cut':
            deck=deck[r:]+deck[:r]
        elif k.move=='swap':
            deck[0],deck[r]=deck[r],deck[0]
        else:
            deck.insert(0,deck.pop(r))
        if k.direction=='direct':
            deck=[deck[j] for j in row]
        else:
            new=[0]*83
            for j,h in enumerate(row):
                new[h]=deck[j]
            deck=new
        assert deck[0]==g
        if k.evolve=='square':
            book[g]=apply(row,row)
        if k.evolve in ('replace','shuffle'):
            book[g]=fresh[cursor] if k.evolve=='replace' else apply(row,fresh[cursor])
            cursor+=1
    return bytes(out),bytes(deck),cursor


@lru_cache(None)
def precompute(stop,setup,inv):
    dest=tables(stop)[1]
    updates=[scatter.inverse(x) if inv else x for x in dest]
    sequence=[]
    row=I
    for new in updates[:83]:
        if setup=='fresh':
            row=new
        else:
            row=apply(row,new) if inv else apply(new,row)
        sequence.append(row)
    return sequence,updates


def forward(k,setup,frame,ranks):
    # Count blocks from the number of releases and distinct cards, without
    # sharing the allocator. Store the action taking old slots to new ones.
    pos=scatter.materials(k.stop)[0]
    original=pos
    if k.init=='frame':
        pos=apply(scatter.shift('swap',pos[frame[-1]]),pos)
    inv=k.direction=='inverse'
    seq,updates=precompute(k.stop,setup,inv)
    lazy=k.order=='lazy'
    refill=k.evolve in ('replace','shuffle')
    if lazy:
        actions=[None]*83
        allocated=0
    else:
        directory=dict(number=I,deck=original,framed=pos)[k.order]
        actions=[seq[x] for x in directory]
        allocated=83
    live=I
    out=bytearray()
    for i,r in enumerate(ranks):
        g=pos.index(r)
        out.append(g)
        if actions[g] is None:
            v=updates[allocated+refill*i]
            if setup=='fresh':
                live=v
            elif inv:
                live=apply(live,v)
            else:
                live=apply(v,live)
            actions[g]=live
            allocated+=1
        step=actions[g]
        pos=apply(step,apply(scatter.shift(k.move,r),pos))
        assert not pos[g]
        if refill:
            v=updates[allocated+i]
            if k.evolve=='shuffle':
                v=apply(step,v) if inv else apply(v,step)
            actions[g]=v
        elif k.evolve=='square':
            actions[g]=bytes(step[j] for j in step)
    return bytes(out),pos,allocated+refill*len(ranks)


def verify(k,setup,frame,wire,ranks,deck,cursor):
    replay,pos,count=forward(k,setup,frame,ranks)
    assert replay==wire and scatter.inverse(pos)==deck
    expected=(len(set(wire)) if k.order=='lazy' else 83)
    expected+=len(wire)*(k.evolve in ('replace','shuffle'))
    assert count==cursor==expected
    if not added(k,setup):
        assert scatter.stream(k,frame,wire,False)==(ranks,pos)


def added(k,setup):
    return setup!='fresh' or k.order=='lazy' or k.evolve in ('replace','shuffle')


def controls(menu):
    rng=random.Random(693)
    src=dict(t.texts())
    checks=Counter()
    for k,setup in menu:
        frame=bytes([50,66,5][:k.start])
        for lang,text in src.items():
            book=t.BOOKS[lang+'first']
            lo=rng.randrange(len(text)-108)
            pt=bytes(book.index(c)+1 for c in text[lo:lo+108])
            wire,d,c=physical(k,setup,frame,pt,True)
            verify(k,setup,frame,wire,pt,d,c)
            assert physical(k,setup,frame,wire,False)==(pt,d,c)
            checks[lang]+=1
        # The same two labels recur. Exactly two lazy initializations.
        top=t.init_deck(t.materials(k.stop)[0],k.init,frame)[0]
        wire=bytes([(top+1)%83,top])*4
        pt,d,c=physical(k,setup,frame,wire,False)
        verify(k,setup,frame,wire,pt,d,c)
        assert len(pt)==8
        checks['returns']+=1
    return checks


def main():
    before=time.monotonic()
    menu=list(programs())
    assert len(menu)==len(set(menu))==1344
    checks=controls(menu)
    print(checks,flush=True)
    mid=time.monotonic()
    packet,other,_=t.packet()
    traces=set()
    counts=Counter()
    readings=[]
    rows=[]
    for k,setup in menu:
        paths=[]
        label=k.tag()+'-'+setup
        for i,w in enumerate(packet):
            frame=w[:k.start]
            wire=w[k.start:]
            pt,d,c=physical(k,setup,frame,wire,False)
            assert len(pt)==len(wire) and frame+wire==other[i]
            verify(k,setup,other[i][:k.start],other[i][k.start:],pt,d,c)
            paths.append(pt)
        if not added(k,setup):
            counts['overlap']+=1
            continue
        counts['programs']+=1
        traces.add(tuple(paths))
        widths=[len(set(x)) for x in paths]
        packet_width=len(set(b''.join(paths)))
        rec=[label,packet_width,*widths]
        counts['panel_pass37']+=sum(x<=37 for x in widths)
        counts['packet_pass37']+=packet_width<=37
        counts['events']+=sum(map(len,paths))
        for lim in (27,30):
            max_prefix=max_run=full=0
            for i,pt in enumerate(paths):
                prefix,longest,runs=t.literal(pt,lim)
                max_prefix=max(max_prefix,prefix)
                max_run=max(max_run,longest)
                full+=prefix==len(pt)
                for lo,hi in runs:
                    if hi-lo>=20:
                        for name,book in t.BOOKS.items():
                            if len(book)==lim:
                                readings.append([label,t.NAMES[i],k.start+lo,name,
                                                 ''.join(book[r-1] for r in pt[lo:hi])])
            rec.extend([max_prefix,max_run,full])
            counts['complete'+str(lim)]+=full
        rows.append(rec)
    counts['distinct_added_traces']=len(traces)
    with (t.OUT/'refill.csv').open('w',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['program','width',*t.NAMES,'prefix27','run27','full27','prefix30','run30','full30'])
        writer.writerows(rows)
    result=dict(checks=checks,counts=counts,readings=readings,
                seconds=dict(checks=mid-before,eyes=time.monotonic()-mid))
    print(result)
    t.save('refill.json',result)


if __name__=='__main__':
    main()
