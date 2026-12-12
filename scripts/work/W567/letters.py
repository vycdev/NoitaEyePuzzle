"""Sensitivity to interpreting letters as including every lowercase character."""
import json
import re
from time import monotonic
from screen import OUT, KEYS, MENU, ALPHABET, load, draw, transform, show
from census import direct, histogram, rectangles, count, WORDS, SIZE, B, C

ALLOWED = frozenset(i for i,c in enumerate(ALPHABET) if c.isalpha() or c==" ")
assert len(ALLOWED)==45


def compare(wires,words):
    rows = direct(wires,words,ALLOWED)
    outputs = []
    for j,(order,sign) in enumerate(MENU):
        keys = [words[k] for k in order]
        packet = []
        for i,w in enumerate(wires):
            text = ''.join(ALPHABET[x] for x in transform(w,keys,sign,True))
            assert max(map(len,re.findall("[A-ZÅÄÖa-o ]+",text)),default=0)==rows[j][i]
            packet.append(text)
        outputs.append(packet)
    maxima = list(map(max,rows))
    best = max(maxima)
    idx = maxima.index(best)
    n = rows[idx].index(best)
    hit = re.search("[A-ZÅÄÖa-o ]{"+str(best)+"}",outputs[idx][n])
    return rows,(best,idx,n,hit.span(),hit[0]),outputs[idx]


def main():
    start = monotonic()
    _,_,wires = load()
    rows,winner,_ = compare(wires,KEYS)
    print(winner)
    d = winner[0]
    masks = histogram(wires,ALLOWED)
    counts = list(map(count,masks))+[0]
    hist = [a-b for a,b in zip(counts,counts[1:])]
    hits,n,v = rectangles(wires,d,ALLOWED)
    packed = masks[d].to_bytes(SIZE//8,"little")
    assert len(hits)==counts[d]
    for a,b,c in hits:
        i = (a*B+b)*C+c
        assert packed[i//8] & (1 << (i%8))
    record = dict(scores=rows,winner=winner,hist=hist,exact_hits=len(hits),
                  exact_tail=len(hits)/SIZE,windows=n,valid=v)
    print(hist,len(hits),n,v)
    for arm in ("N1","keys"):
        maxima = []
        for i in range(199):
            w,words = draw(arm,i,wires)
            _,best,packet = compare(w,words)
            if not maxima or best[0]>max(maxima):
                selected = (i,best,words)
                top = packet
            maxima.append(best[0])
            if arm=="keys":
                a,b,c = [axis.index(k) for axis,k in zip(WORDS,words)]
                idx = (a*B+b)*C+c
                assert sum((mask >> idx)&1 for mask in masks)-1 == best[0]
        nhits = sum(v>=d for v in maxima)
        record[arm] = dict(winner=selected,maxima=maxima,hits=nhits,p=(nhits+1)/200)
        show((arm,nhits,selected),top)
    (OUT/"letters.json").write_text(json.dumps(record)+"\n")
    print(monotonic()-start)


if __name__=="__main__":
    main()
