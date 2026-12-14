"""Audit the cross-language double match on one of the synthetic packets."""
import random
import time
from inputs import SEED, books, cells, save, wires
from checks import encode
from power import plant
from search import Index, test, pattern


def main():
    start = time.perf_counter()
    rng = random.Random(SEED)
    library = {lang:(src,starts[:512]) for lang,src,starts,_ in books()}
    settings = {cell.name:cell for cell in cells()}
    for lang,name in [('EN','D9-g-1'),('FI','D-s-1'),('EN','D1-s-3'),('FI','D9-g-3')]:
        cell = settings[name]
        rows,offsets,key = plant(rng,cell,*library[lang],details=True)
    src,starts = library['FI']
    original = b''.join(src[o:o+64] for o in offsets)
    en,indices = library['EN']
    for text,positions in library.values():
        result = test(cell,Index(text,positions),wires(rows,cell))
        assert not result['cap'] and result['pairs']==[1,1,1]
    matches = []
    for i in indices:
        if pattern(en[i:i+64])!=pattern(original[:64]):
            continue
        for j in indices:
            seq = en[i:i+64]+en[j:j+64]
            if pattern(seq)!=pattern(original):
                continue
            mapping = dict(zip(seq,original))
            assert len(mapping)==len(set(mapping.values()))
            translated = {letter:key[c] for letter,c in mapping.items()}
            assert tuple(encode(cell,en[o:o+64],translated) for o in (i,j))==wires(rows,cell)
            matches.append(dict(offsets=[i,j],literal=all(mapping[c]==(29 if c==26 else c) for c in mapping)))
    assert len(matches)<=1
    record = dict(FI=offsets,EN=matches,seconds=time.perf_counter()-start)
    save('alias',record)
    print(record)


if __name__=='__main__':
    main()
