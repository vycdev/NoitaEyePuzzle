"""Known-mask practice cases, deliberately wrong delays and paired edits."""
from collections import Counter
import statistics
import time
from core import *

def stats(z,start,bar):
    counts = conflicts(z,start)
    bad = sum(g==p for row in z for g,p in zip(row,[bar]+row))
    return counts,bad

def qualify(lib,rows):
    data = []
    sizes = list(map(len,rows))
    for lang in ['EN','FI']:
        for idx,(stop,start,width,typ) in enumerate(FAMILIES):
            r = rng('plant',lang,idx)
            d = [0,4095,r.randrange(1,4095)][(idx+(lang=='FI'))%3]
            B = DECKS[stop]
            bar = s.first_prev(B,start)
            plain,reps = packet(lang,start,sizes,r)
            z,redraws,key = internal(plain,lang,B,start,r)
            for t,zz in zip(plain,z):
                # Replay by following each card's slot through the letter moves.
                slots = {i:g for i,g in enumerate(B)}
                for x,g in zip(t,zz):
                    assert slots[key['slots'][x]]==g
                    slots = {j:slots[a] for j,a in enumerate(key['Ulist'][x])}
            n = max(sizes)-start
            masks = list(mask_rows(stop,d,width,typ,n))
            g = print_cards(B,start,z,width,masks)
            wire = [head[:start]+body for head,body in zip(rows,g)]
            doubles = sum(x==y for seq in g for x,y in zip(seq,seq[1:]))
            if width==82:
                assert not doubles
            assert openings(wire,start)==TIES['opening_pairs']
            controls = []
            for shift in [0,1]:
                dd = (d+shift)%4096
                output = (ct.c_ushort*(6+2*len(SPANS)))()
                result = ct.create_string_buffer(sum(sizes))
                assert lib.scan(stop,start,width,typ,dd,1,bytes(B),bytes(sizes),flat(wire),output,result)==1
                mm = list(mask_rows(stop,dd,width,typ,n))
                cards = undo(B,start,g,width,mm)
                assert result.raw == flat([x[:start]+zz for x,zz in zip(wire,cards)])
                assert print_cards(B,start,cards,width,mm)==g
                counts,bad = stats(cards,start,bar)
                assert counts==list(output)[6:] and bad==output[0]
                if not shift:
                    assert cards==z and not any(output)
                controls.append([bad,sum(counts[::2]),sum(counts[1::2]),sum(bool(a or b) for a,b in zip(counts[::2],counts[1::2]))])
            data.append([lang,stop,start,width,TYPES[typ],d,reps,redraws,doubles,*controls])
    assert len(data)==96 and any(row[8] for row in data)
    return data

def summary(hist):
    return dict(median=statistics.median(hist.elements()),le4=sum(hist[x] for x in range(1,5)),censored=hist[41],hist=dict(sorted(hist.items())))

def forks(lib,N=2000):
    cells = []
    for lang,k in it.product(['EN','FI'],range(1,5)):
        text,_ = book(lang)
        r = rng('forks',lang,k)
        hist = {w:Counter() for w in [0,82,83]}
        delta = Counter()
        redrawn=0
        for i in range(N):
            # Paired across both outputs. Equal weight up to rounding on 24 schedules.
            stop,start,typ = list(it.product(STOPS,(1,3),range(4)))[i%24]
            B = DECKS[stop]
            z,attempts,_ = internal(nc.make_pair(r,text,k),lang,B,start,r)
            redrawn+=attempts-1
            d = r.randrange(4096)
            def value(pair):
                a,b = pair
                assert a[:20]==b[:20] and a[20]!=b[20]
                x = v.fork_length(a,b,20,4)
                y = nc.xq([g!=h for g,h in zip(a[20:],b[20:])],4)
                assert x==((40,True) if y is None else (y,False))
                return y or 41
            unmasked = value(z)
            hist[0][unmasked]+=1
            for width in [82,83]:
                buf = ct.create_string_buffer(160)
                lib.fork(stop,start,width,typ,d,bytes(B),flat(z),buf)
                printed = [list(buf.raw[:80]), list(buf.raw[80:])]
                if i<24:
                    assert printed==print_cards(B,start,z,width,list(mask_rows(stop,d,width,typ,80)))
                masked = value(printed)
                hist[width][masked]+=1
                if width==83:
                    assert masked==unmasked
                else:
                    delta['later' if masked>unmasked else 'earlier' if masked<unmasked else 'same']+=1
        cells.append(dict(lang=lang,k=k,keys_redrawn=redrawn,n=N,sd_change=delta,
                          distributions={w:summary(h) for w,h in hist.items()}))
        print(lang,k,[(w,h[41],sum(h[x] for x in range(1,5))) for w,h in hist.items()],flush=True)
    return cells

if __name__=='__main__':
    tic = time.monotonic()
    lib = native()
    rows = inputs()
    data = qualify(lib,rows)
    t = time.monotonic()
    print('qualified',len(data),'wrong passes',sum(not any(z[-1]) for z in data),'seconds',t-tic,flush=True)
    edits = forks(lib)
    dump('controls.json',dict(fields='language stop frame width schedule delay text_trials key_trials printed_doubles true wrong'.split(),
          check_fields='internal_bar_or_double left right bad_stretches'.split(),plants=data,forks=edits,
          seconds=dict(plants=t-tic,forks=time.monotonic()-t)))
