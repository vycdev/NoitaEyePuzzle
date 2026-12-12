"""Replay by parallel intersection of candidate order masks, one per window start."""
from itertools import permutations
import json
import time
import ceilings
import joins
import maze as m


def masks(c,sign):
    # Bit j encodes one read order and one start column. Build directly from
    # ciphertext by testing how many copies of each plaintext letter map into it.
    need = [[[0]*30 for _ in range(4)] for _ in range(16)]
    fixed = 0
    for j,order in enumerate(permutations(range(4))):
        if order==(3,0,1,2):
            fixed = 15<<(4*j)
        track = [col for col in order for _ in range(col,len(c),4)]
        counts = [[0]*30 for _ in range(4)]
        for i,col in enumerate(track):
            for x in range(30):
                if (x+sign*(12,22,24,0)[i%4])%83==c[i]:
                    counts[col][x] += 1
        for r in range(4):
            bit = 1<<(4*j+r)
            for k in range(4):
                for x,n in enumerate(counts[(k+r)%4]):
                    for t in range(1,min(n+1,16)):
                        need[t][k][x] |= bit
    assert fixed
    return need,fixed


def verify(texts,info,fixed,free):
    # At width free+1 all 96 bits must disappear. All payloads have room
    # from each residue because the asserted ceilings are below 16.
    need,mask = info
    assert fixed<=free<16
    f = g = 0
    first = need[1]
    for s in texts:
        for i in range(len(s)-fixed+1):
            v = first[0][s[i]] & first[1][s[i+1]] & first[2][s[i+2]] & first[3][s[i+3]]
            if not v:
                continue
            g = max(g,4)
            if v&mask:
                f = max(f,4)
            for k in range(4,min(len(s)-i,free+1)):
                x = s[i+k]
                copies = 1+sum(s[i+h]==x for h in range(k-4,-1,-4))
                v &= need[copies][k%4][x]
                if not v:
                    break
                g = max(g,k+1)
                if v&mask:
                    f = max(f,k+1)
    assert (f,g)==(fixed,free),(f,g,fixed,free)
    return [f,g]


def main():
    start = time.perf_counter()
    rec = json.loads((m.OUT/'ceilings.json').read_text())
    out = {}
    for lang in ['EN','FI']:
        texts = ceilings.runes(lang)
        out[lang] = {}
        for sign in [1,-1]:
            row = rec[lang][str(sign)]
            results = [verify(texts,masks(c,sign),a,b)
                       for c,a,b in zip(joins.packet(),row['fixed'],row['free'])]
            out[lang][sign] = results
            print(lang,sign,results,flush=True)
    out['seconds'] = time.perf_counter()-start
    print(out['seconds'])
    (m.OUT/'verified.json').write_text(json.dumps(out,indent=1)+'\n')


if __name__=='__main__':
    main()
