"""Printed-card error bound at fixed text. This program never constructs a key."""
from collections import Counter,defaultdict
import ctypes as C
import itertools
import time
from inputs806 import I, TMP, eyes, packets, slots, source, save, rng
from practice import exercise

lib = C.CDLL(str(TMP/'misprints.so'))
lib.batch.argtypes = [C.c_int,C.c_int,C.c_int,C.c_void_p,C.c_int,C.c_int,C.c_int,
                      C.c_int,C.c_int,C.c_void_p,C.c_int,C.c_void_p,C.c_void_p,C.c_double]
lib.batch.restype = C.c_int
elapsed = [0.,0.]


def losses(sizes,wires,s,law,frame,count,texts):
    assert count>0 and len(set(map(len,wires)))==1
    n = len(wires[0])
    wire = b''.join(wires)
    assert len(texts)==len(wire)*count
    out = C.create_string_buffer(count)
    both = []
    for r in (0,1):
        start = time.process_time()
        ok = lib.batch(r,sum(sizes),len(sizes),bytes(sizes),n,len(wires)-1,s,
                       int(law=='always'),int(frame==3),wire,count,texts,out,1480-elapsed[r])
        elapsed[r]+=time.process_time()-start
        if not ok:
            raise TimeoutError('bound CPU')
        both.append(out.raw)
    assert both[0]==both[1]
    return both[0]


def direct(sizes,wires,texts,s,mode,frame):
    # Exhaust every initial deletion and each letter's independent ordered list.
    choices = []
    for t,w in zip(texts,wires):
        one = []
        for g in range(-1,sizes[t[0]] if frame==3 else 0):
            row=[]
            state=s
            for i,(x,v) in enumerate(zip(t,w)):
                legal=list(range(sizes[x]))
                if not i and g>=0:
                    legal.remove(g)
                if i and x==t[i-1]:
                    legal.remove(row[-1][1])
                if not legal:
                    break
                if len(legal)>1 or mode=='always':
                    state=I.step(state)
                row.append((x,legal[I.draw(len(legal),state)],v))
            else:
                one.append(row)
        choices.append(one)
    best=255
    for combo in itertools.product(*choices):
        entries=list(itertools.chain(*combo))
        miss=0
        for x,m in enumerate(sizes):
            miss+=min(sum(y==x and slots[j]!=v for y,j,v in entries)
                      for slots in itertools.combinations(range(sum(sizes)),m))
        best=min(best,miss)
    return best


def controls(data,starts,sizes):
    r = rng('misprints')
    trials=0
    for m in ((1,1,2),(2,2,3),(1,3,4)):
        for f,mode in itertools.product((1,3),('pause','always')):
            for k in range(60):
                s = r.randrange(1,2147483647)
                wires = [bytes(r.choices(range(sum(m)),k=8)) for _ in range(k%2+1)]
                texts = [bytes(r.choices(range(len(m)),k=8)) for w in wires]
                y = direct(m,wires,texts,s,mode,f)
                assert losses(m,wires,s,mode,f,1,b''.join(texts))[0]==y
                trials+=1
    known=0
    for events,g,s,mode,k in exercise(data,starts,sizes)[1]:
        if k>=6:
            continue
        texts=b''.join(t for _,t in events)
        actual=b''.join(w for w,_ in events)
        for e in (0,1,4,8,16,32):
            other=bytearray(actual)
            for i in r.sample(range(128),e):
                other[i]=(other[i]+r.randint(1,82))%83
            assert losses(sizes,(other[:64],other[64:]),s,mode,3 if g>=0 else 1,1,texts)[0]<=e
            known+=1
    return trials,known


def bound(sizes,wires,s,mode,f,texts,packed):
    sets=[]
    for w in wires:
        ls=losses(sizes,[w],s,mode,f,len(texts),packed)
        groups=defaultdict(list)
        for i,k in enumerate(ls):
            if k!=255:
                groups[k].append(i)
        sets.append(groups)
    a,b=sets
    by_sum=Counter()
    for i,aa in a.items():
        for j,bb in b.items():
            by_sum[i+j]+=len(aa)*len(bb)
    assert by_sum
    above=min(by_sum)
    selected=0
    for score in sorted(by_sum):
        if selected+by_sum[score]>10000:
            above=score
            break
        selected+=by_sum[score]
    else:
        above=129
    pairs=[]
    lower=[]
    for i in a:
        for j in b:
            if i+j<above:
                for x,y in itertools.product(a[i],b[j]):
                    pairs.append(texts[x]+texts[y])
                    lower.append(i+j)
    assert len(pairs)==selected
    reported=above
    refined=None
    if selected:
        scores=losses(sizes,wires,s,mode,f,selected,b''.join(pairs))
        assert all(q>=z for q,z in zip(scores,lower))
        refined=min(scores)
        reported=min(above,refined)
    return dict(local=[min(a),min(b)],tested=selected,first_outside=above,
                min_checked=refined,lower=reported)


def main():
    before,wall=time.process_time(),time.monotonic()
    data,starts,sizes,info=source()
    checked=controls(data,starts,sizes)
    print('checks',checked,flush=True)
    rows,decks,_=eyes()
    texts=list(dict.fromkeys(data[i:i+64] for i in starts))
    packed=b''.join(texts)
    results=[]
    for packet,rr,dd in packets(rows,decks):
        for d,(B,s) in dd.items():
            for f in (1,3):
                wires,_=slots(rr,B,f)
                cell=dict(packet=packet,deck=d,frame=f)
                for mode in ('pause','always'):
                    cell[mode]=bound(sizes,wires,s,mode,f,texts,packed)
                results.append(cell)
                if packet=='eyes':
                    print(cell,flush=True)
        other=time.process_time()-before-sum(elapsed)
        assert max(elapsed)+other<1500
        print(packet,elapsed,other,flush=True)
        save('misprints.json',dict(controls=checked,route_cpu=elapsed,common_cpu=other,
                                   cells=results,wall=time.monotonic()-wall))


if __name__=='__main__':
    main()
