"""Multiplicity-matched multi-sign calibration using anonymous class sizes."""
from calibrate import *


def spectrum(y):
    return sorted(Counter(y).values())


def draw(src,head,sizes,rng):
    w=sum(sizes)
    a=rng.randrange(src.n-len(src.ends)*(w-1))
    for r,end in enumerate(src.ends):
        if a+w<=end: break
        a+=w-1
    mask=src.mask[a:a+w]
    ns=sum(mask)
    while True:
        rng.shuffle(sizes)
        cuts=list(accumulate(sizes))
        if ns not in cuts: continue
        k=cuts.index(ns)+1
        if max(sizes[:k])<2 or 1 not in sizes[k:]: continue
        labels=rng.sample(range(83),len(sizes))
        segments=[bytes([v])*freq for v,freq in zip(labels,sizes)]
        letters=list(b''.join(segments[k:]))
        spaces=list(b''.join(segments[:k]))
        if mask[0] and set(spaces)=={head}: continue
        break
    while True:
        rng.shuffle(letters)
        rng.shuffle(spaces)
        stream=[iter(letters),iter(spaces)]
        y=bytes(next(stream[i]) for i in mask)
        if legal(y,head): break
    freq=Counter(y)
    candidates=[]
    for i,b in enumerate(mask):
        if b and freq[y[i]]>1:
            for j,c in enumerate(mask):
                if not c and freq[y[j]]==1:
                    if i==0 and y[j]==head or j==0 and y[i]==head: continue
                    if j>0 and j-1!=i and y[j-1]==y[i]: continue
                    if j+1<w and j+1!=i and y[j+1]==y[i]: continue
                    candidates.append((i,j))
    assert candidates
    i,j=rng.choice(candidates)
    z=bytearray(y)
    z[i],z[j]=z[j],z[i]
    z=bytes(z)
    assert legal(z,head) and Counter(z)==freq and spectrum(z)==sorted(sizes)
    for wire,positive in [(y,True),(z,False)]:
        assert explicit(wire,mask)[0]==positive
        assert len({v for v,b in zip(wire,mask) if b}&{v for v,b in zip(wire,mask) if not b})==int(not positive)
        assert Source([''.join(' ' if b else 'X' for b in mask)]).scan([wire])[0][0][0]==positive
    return y,z,[r+1,a-(src.ends[r-1] if r else 0),ns,k,i,j]


def main():
    t=perf_counter()
    head,packet,_=eyes()
    sources={l:Source(verse(l)) for l in BOOKS}
    rows=[]
    for case in range(24):
        lang=list(BOOKS)[case%2]
        src=sources[lang]
        rng=Random(seed('spectrum',case))
        good,bad,info=zip(*(draw(src,head,spectrum(y),rng) for y in packet))
        rows.append(dict(case=case,edition=lang,windows=info,
                         positive=trial(src,head,good,f'many-pos-{case}'),
                         negative=trial(src,head,bad,f'many-neg-{case}')))
        print(case,lang,rows[-1]['positive']['calls'][0],rows[-1]['negative']['calls'][0],round(perf_counter()-t,2),flush=True)
    summary={k:sum(r[k]['calls'][0] for r in rows) for k in ('positive','negative')}
    print(summary)
    dump('many.json',dict(rows=rows,summary=summary,seconds=perf_counter()-t))


if __name__=='__main__': main()
