"""Small standalone W556 certificate. Only the two public derived input/source files."""
import csv
import re
from pathlib import Path

def source():
    row=next(x for x in Path('notes/gather/GATHER_2259.md').read_text().splitlines()
             if x.startswith('| F2259-9 |'))
    h,s=re.findall('"([^"]+)"',row)[:2]
    return [' '.join(re.findall('[A-Z]+',t.upper().replace('10','TEN').replace('4','FOUR'))) for t in (h,s)]

def wire():
    names='east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()
    by={n:[] for n in names}
    with open('data/derived/trigrams.csv') as f:
        for r in csv.DictReader(f):
            v=by[r['message']]
            assert int(r['index'])==len(v)
            v.append(int(r['digits_base5'],5))
    assert all(v[1]==66 for v in by.values())
    w=[x for n in names for x in by[n][2:]]
    assert len(w)==1018
    return w

def main():
    h,s=source()
    # Only the letters from THE before RED up to THE before FIRE
    # affect the parity difference. The heading cancels.
    f=s.index('THE RED')
    g=s.index('THE FIRE')
    inside=s[f:g]
    assert all(inside.count(c)%2==0 for c in 'THE')
    assert all((h+s)[:len(h)+f].count(c)%2==(h+s)[:len(h)+g].count(c)%2 for c in 'THE')
    w=wire()
    low=len(inside.replace(' ',''))
    high=len(inside)
    triples=list(zip(w,w[1:],w[2:]))
    for gap in range(low,high+1):
        assert not any(a==b for a,b in zip(triples,triples[gap:]))
    print('THE counts',tuple(inside.count(c) for c in 'THE'))
    print('No equal triples at separations',low,'through',high)
if __name__=='__main__':main()
