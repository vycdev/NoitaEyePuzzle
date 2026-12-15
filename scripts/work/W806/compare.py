"""Follow-up 1. Compile compare.cpp first. Positive lists exist in memory only."""
import ctypes as C
import json
import time
from collections import Counter
from inputs806 import (I, L, OUT, TMP, eyes, packets, slots, rng, source, save)
from ordered import primary
from practice import exercise, check
from screen import group_data,index_filter

lib = C.CDLL(str(TMP/'compare.so'))
lib.run.argtypes = [C.c_int,C.c_void_p,C.c_int,C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_int,C.c_void_p]
lib.run.restype = None
cpu = [0.,0.]


def native(sizes,wires,choices,s):
    n = len(wires[0])-1
    assert all(len(w)==n+1 for w in wires)
    assert all(len(t)==n for t in choices)
    assert max(sizes)==10 and sum(sizes)==83 and len(sizes)==30
    ws,ts = b''.join(wires),b''.join(choices)
    answers = []
    m = (C.c_int*30)(*sizes)
    for r in range(2):
        st = time.process_time()
        out = C.create_string_buffer(len(wires)*len(choices))
        lib.run(r,m,n,len(wires),len(choices),ws,ts,s,out)
        cpu[r] += time.process_time()-st
        assert cpu[r] < 1500
        answers.append(out.raw)
    assert answers[0] == answers[1]
    return answers[0]


def verify(data,starts,sizes):
    _,cases = exercise(data,starts,sizes)
    total = 0
    for events,g,s,mode,k in cases:
        for cards,t in events:
            if k == 7 or g==cards[0]:
                continue
            for n in (1,4,9,15,20,24,40,64):
                result = native(sizes,[cards[:n]+bytes([g%256])],[t[:n]],s)
                for i,law in enumerate(('pause','always')):
                    check(sizes,[(cards[:n],t[:n])],g,s,law,bool(result[0] & (1<<i)))
                    total += 1
    return total


def more(rows,decks,arm,n):
    r = rng('extra-'+arm)
    for _ in range(n):
        if arm == 'labels':
            p = list(range(83))
            r.shuffle(p)
            a = rows.copy()
            for i in (0,6):
                a[i] = rows[i][:1]+[p[v] for v in rows[i][1:]]
            yield a,decks
        else:
            p = list(range(74))
            r.shuffle(p)
            yield rows,{d:([b[i] for i in p]+b[74:],s) for d,(b,s) in decks.items()}


def extension(data,starts,wire,t,sizes,g,s,B,frame):
    book,_ = primary(sizes,[(wire[:len(t)],t)],g,s,'pause')
    seen = Counter()
    prev = g
    for j,(v,x) in enumerate(zip(wire,t)):
        if sizes[x] == 1:
            seen['singleton'] += 1
        if prev >= 0 and book[prev] == x and sizes[x] == 2:
            seen['pair'] += 1
        prev = v
    pools = [[i for i,y in enumerate(book) if y==x] for x in range(len(sizes))]
    assert L.encode_pause(B,pools,[t],s,'c'+str(frame),[B[80]])[0][frame:] == [B[i] for i in wire[:len(t)]]
    assert I.replay(pools,[list(zip(wire[:len(t)], [g]+list(wire[:len(t)-1])))],s)
    hits = []
    for offset in starts:
        if data[offset:offset+len(t)] != t:
            continue
        row = dict(forced_pauses=seen)
        for law in ('always','pause'):
            for n in range(1,65):
                r = check(sizes,[(wire[:n],data[offset:offset+n])],g,s,law)
                if r != 'ok':
                    row[law] = [n,r]
                    break
            else:
                row[law] = [65,'no failure']
        hits.append(row)
    return hits


def main():
    before = time.monotonic()
    data,starts,sizes,_ = source()
    checked = verify(data,starts,sizes)
    rows,decks,_ = eyes()
    screen = json.loads((OUT/'screen.json').read_text())
    groups = group_data(data,starts,0)
    menu = []
    for d,(_,s) in decks.items():
        for f in (1,3):
            wires,_ = slots(rows,decks[d][0],f)
            for k,n in enumerate((24,20)):
                free,_ = index_filter(wires[k][:n],groups[n],sizes,0)
                menu.append((d,s,f,k,n,free))
    original = list(packets(rows,decks))
    details = []
    totals = Counter()
    def score(packs,compare):
        maxima = [0]*len(packs)
        for d,s,f,k,n,free in menu:
            if not free:
                continue
            wires = []
            for rr,dd in packs:
                B = dd[d][0]
                v = bytes(B.index(c) for c in rr[k*6][f:f+n])
                g = B.index(rr[k*6][2]) if f==3 else 255
                wires.append(v+bytes([g]))
            choices = list(free)
            ok = native(sizes,wires,choices,s)
            totals['prefix_cells'] += len(ok)
            for j,w in enumerate(wires):
                bits = ok[j*len(choices):(j+1)*len(choices)]
                counts = [bits.count(i) for i in (1,2,3)]
                maxima[j] = max(maxima[j],counts[0],counts[1])
                if compare:
                    label = original[j][0]
                    target = next(z for z in screen['cells'] if (z['packet'],z['deck'],z['frame']) == (label,d,f))
                    for a,law in enumerate(('pause','always')):
                        assert counts[a]+counts[2] == target[law][0]['panels'][k]['survive'][0]
                if not sum(counts):
                    continue
                g = -1 if w[-1]==255 else w[-1]
                for i,b in enumerate(bits):
                    if not b:
                        continue
                    t = choices[i]
                    for a,law in enumerate(('pause','always')):
                        check(sizes,[(w[:-1],t)],g,s,law,bool(b & (1<<a)))
                    totals['positive_union'] += 1
                    if compare and j == 0:
                        B = decks[d][0]
                        wire = slots(rows,B,f)[0][k]
                        details.append(dict(deck=d,frame=f,panel=k,bits=b,
                                            extension=extension(data,starts,wire,t,sizes,g,s,B,f)))
        return maxima
    base = score([(r,d) for _,r,d in original],True)
    result = dict(checked=checked,base=base,actual=details)
    print(result,flush=True)
    for arm in ('labels','head'):
        dist = Counter()
        iterator = more(rows,decks,arm,9999)
        for i in range(0,9999,250):
            dist.update(score([next(iterator) for _ in range(min(250,9999-i))],False))
            if i%2000==0:
                print(arm,i,dist,cpu,flush=True)
        result[arm] = dict(hist=dist,upper_plus_one=1+sum(v for k,v in dist.items() if k>=base[0]))
    result.update(totals=totals,route_cpu=cpu,wall=time.monotonic()-before)
    print(result,flush=True)
    save('compare.json',result)


if __name__ == '__main__':
    main()
