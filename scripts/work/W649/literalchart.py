"""Palette exception certificates with printed masks and anonymous glyph ranks."""
from capacity import PALETTES, rng_for
from chart import bound
from screen import (ALPHABET, KEYS, LENGTHS, OUT, R, WORD, books, eyes, json,
                    tables, time, walk)
from functools import lru_cache

PAL=PALETTES+[sorted(PALETTES[-1]+[ALPHABET.index(c) for c in '/0123456789'])]
assert len(set(PAL[-1]))==67


@lru_cache(None)
def reverse(mask,rank):
    return [walk(x,mask,rank,True) for x in R]


def schedule(key,start,base):
    # Rotate first ten forward maps, then add d on each wrap relative
    # to the new origin. Subtract the omitted preceding cumulative constant.
    word=WORD[::1 if key[0]=='F' else -1]
    d=(base[10][0]-base[0][0])%83
    offset=base[start-1][0] if start and key[3]=='S' else 0
    total=0
    enc=[]
    dec=[]
    for t in range(135):
        q,i=divmod(t+start,10)
        enc.append([(x+q*d-offset)%83 for x in base[i]])
        m=ord(word[i])-64
        mask=f'{m:05b}'[::1 if key[1]=='P' else -1]
        a=int(mask,2) if key[1]=='V' else m
        total=(total+a if key[-1]=='S' else a)%83
        inv=reverse(mask,key[2])
        dec.append([inv[(y-total)%83] for y in R])
        assert all(dec[-1][y]==x for x,y in enumerate(enc[-1]))
    return enc,dec


def by_times(packet,skip):
    rows=[[] for _ in R]
    for i,line in enumerate(packet):
        for t in range(skip,len(line)):
            rows[line[t]].append(t)
    return rows


def main():
    start=time.perf_counter()
    rng=rng_for('literalchart')
    samples=[parts for _,parts in books()]
    packet,_,_=eyes()
    rows=[by_times(packet,skip) for skip in [0,23]]
    # Encode layers by multiplicity without crossing time boundaries.
    layers=[]
    for counts in rows:
        mask=[]
        for times in counts:
            words=[]
            for t in times:
                j=0
                while j<len(words) and words[j]&(1<<t):
                    j+=1
                if j==len(words):
                    words.append(0)
                words[j]|=1<<t
            mask.append(words)
        layers.append(mask)
    out={}
    for key in KEYS:
        base=tables(key)[0]
        for phase in range(10):
            enc,dec=schedule(key,phase,base)
            chart=rng.sample(R,83)
            plant=[[chart[enc[t][x]] for t,x in enumerate(poem[:n-1])]
                   for n,poem in zip(LENGTHS,samples[phase%2])]
            result=[]
            for p,pal in enumerate(PAL):
                bad=[0]*83
                for t,f in enumerate(enc):
                    good={f[x] for x in pal}
                    for y in R:
                        if y not in good:
                            bad[y]|=1<<t
                if not p:
                    occurrences=by_times(plant,0)
                    assert all(not any(bad[x]&(1<<t) for t in occurrences[chart[x]]) for x in R)
                prohibited=[x not in pal for x in R]
                costs=[[int(prohibited[x]) for x in inv] for inv in dec]
                ans=[]
                for layer,times in zip(layers,rows):
                    mat=[[sum(bin(word&v).count('1') for word in group) for v in bad]
                         for group in layer]
                    assert mat==[list(map(sum,zip(*(costs[t] for t in ts)))) if ts else [0]*83
                                 for ts in times]
                    ans.append(bound(mat))
                result.append(ans)
            out[key+str(phase)]=result
    for s in 'CS':
        print(s)
        for series in zip(*(v for k,v in out.items() if k[3]==s)):
            print([(min(x[0] for x in a),max(x[0] for x in a)) for a in zip(*series)])
    elapsed=time.perf_counter()-start
    print(elapsed)
    (OUT/'literalchart.json').write_text(json.dumps(dict(bounds=out,seconds=elapsed),
                                                  separators=(',',':'))+'\n')

if __name__=='__main__':
    main()
