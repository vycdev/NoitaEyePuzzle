"""Standalone W782 exclusion checker. Standard library only, no search code.

Run at the repo root after cover.py, or use the checked-in cover.json.
This needs only the target subsets, not the proof of minimum cardinality.
"""
import csv
from functools import lru_cache
import json
from pathlib import Path
import re
import unicodedata


def shuffle(s,n,draws):
    a = list(range(n))
    for i in range(n-1,n-1-draws,-1):
        s = 16807*s % 2147483647
        j,r = divmod(i*s,2147483647)
        if 2*r>2147483647:
            j += 1
        a[i],a[j] = a[j],a[i]
    return a,s


@lru_cache(None)
def table(label):
    stop,orientation,lang,columns = label.split('/')[1:-1]
    assert lang=='FI30'
    deck,s = shuffle(234899046,83,dict(s9=9,s82=82,single=83)[stop])
    output = []
    for row in range(31):
        q,s = shuffle(s,82,81)
        out = q if orientation=='row' else [q.index(i) for i in range(82)]
        output.append([out[j if columns=='id' else 82*j//30] for j in range(30)])
    return deck,output


def allowed(label,raw,c,deck=None):
    B,Q = table(label)
    prev = raw[c-1]
    live = [g for g in (B if deck is None else deck) if g!=prev]
    rows = Q if c==3 and label.endswith('/c3') else Q[:-1]
    return {j for row in rows for j,index in enumerate(row) if live[index]==raw[c]}


if __name__=='__main__':
    labels = [r['label'] for r in json.loads(Path('results/work/W756/split.json').read_text())
              if r['split_ok']]
    assert len(labels)==12
    raw = {'east1':[], 'east4':[]}
    with open('data/derived/trigrams.csv',newline='') as f:
        for line in csv.DictReader(f):
            if line['message'] in raw:
                dst = raw[line['message']]
                assert int(line['index'])==len(dst)
                dst.append(int(line['digits_base5'],5))
    source = Path('data/reference_texts/kalevala_finnish_pg7000.txt').read_text(encoding='utf-8')
    text = re.sub('[^A-ZÅÄÖ]+',' ',unicodedata.normalize('NFC',source).upper()).strip()
    assert len(text)==539802
    alpha = 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ '
    result = json.loads(Path('results/work/W782/cover.json').read_text())
    for name in raw:
        clocks = result['eyes'][name]['raw_c']
        assert clocks and min(clocks)>=3 and max(clocks)<=(24 if name=='east1' else 20)
        for label in labels:
            f = int(label[-1])
            checks = [{alpha[j] for j in allowed(label,raw[name],c)} for c in clocks]
            assert not any(all(text[i+c-f] in ok for c,ok in zip(clocks,checks))
                           for i in range(len(text)-63))
        print(name,clocks,len(labels),'cells empty')
