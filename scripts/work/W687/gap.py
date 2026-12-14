"""Common relabelling of both decks. Also replay via inverse renaming of data."""
from collections import Counter
import time
from random import Random
import source as s
import primary as p
from reference import extra_seeds


pace = lambda: None


def compare(packet,other,freeze,value):
    rng = Random(value)
    cards = [c for c in p.D[:74] if c not in freeze]
    # One physical rename across both orders in each replicate.
    pairs = []
    inverses = []
    for _ in range(9999):
        if _%128==0:
            pace()
        labels = bytes(rng.sample(cards,len(cards)))
        pi = bytes.maketrans(bytes(cards),labels)
        left,right = p.D.translate(pi),p.SHORT.translate(pi)
        assert left[74:] == right[74:] == p.TAIL
        assert all(pi[x]==x for x in freeze)
        pairs.extend((left,right))
        inverses.append(bytes.maketrans(labels,bytes(cards)))
    fixed = [p.D,p.SHORT]
    a,b = p.checked(packet,fixed,other)
    scores = p.checked(packet,pairs,other)
    # Third route for the null: keep both decks and relabel all data.
    # Prefix equivalence is preserved even if an earlier label is repeated.
    clocks,glyphs=map(bytes,zip(*p.observations(other)))
    for i in range(0,len(inverses),64):
        group=inverses[i:i+64]
        permutations=b''.join(inv[:83] for inv in group)
        for k,deck in enumerate(fixed):
            out=p.ct.create_string_buffer(len(group))
            stop=p.I(1)
            p.lib.kf2088_scan(glyphs,clocks,bytes(p.ranks(deck)),1,permutations,len(group),
                              1,p.ct.byref(stop),1,out,None)
            assert list(out.raw)==scores[2*i+k:2*(i+len(group)):2]
            pace()
    for i in (0,len(inverses)-1):
        renamed=[row[:1]+row[1:].translate(inverses[i]) for row in other]
        assert p.actual(renamed,fixed)==scores[2*i:2*i+2]
    d,short = scores[::2],scores[1::2]
    gaps = [x-y for x,y in zip(d,short)]
    tests = dict(D=p.summarize(a,d),D9=p.summarize(b,short),
                 gain=p.summarize(a-b,gaps),
                 loss=p.summarize(b-a,[-x for x in gaps]))
    paired = Counter(zip(d,short))
    return dict(tests=tests,permutable=len(cards),
                joint=[[x,y,n] for (x,y),n in sorted(paired.items())])


def run():
    t0 = time.perf_counter()
    a,b = p.eye_packet()
    assert all(r[1:3]==bytes([66,5]) for r in a)
    results,raw,corrected = {},{},{}
    for (name,freeze),value in zip([('deal',()),('header',(66,5))],extra_seeds()[:2]):
        results[name] = compare(a,b,freeze,value)
        for k,r in results[name]['tests'].items():
            raw[name+'/'+k]=r['numerator']
        print(name,raw,time.perf_counter()-t0,flush=True)
    running = 0
    for i,k in enumerate(sorted(raw,key=raw.get)):
        running = max(running,(len(raw)-i)*raw[k])
        corrected[k] = min(10000,running)
    p.write('gap',dict(results=results,holm_over_10000=corrected,seconds=time.perf_counter()-t0))


if __name__ == '__main__':
    assert __debug__
    run()
