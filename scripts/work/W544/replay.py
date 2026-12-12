"""Reparse and check each stored witness against canonical first occurrences."""
import csv
import hashlib
import json
import re
import time
import unicodedata
from collections import Counter
from pathlib import Path

OUT = Path('results/work/W544')


def parse(lang):
    en = lang=='EN'
    file = 'english_pg5186' if en else 'finnish_pg7000'
    s = Path('data/reference_texts/kalevala_'+file+'.txt').read_text('utf-8-sig')
    s = s.split('\nEPILOGUE' if en else '*** END')[0]
    sep = r'^RUNE [IVXL]+\.\n.*\n' if en else r'^ +[^\W\d_]+ runo *\n'
    blocks = re.split(sep,s,flags=re.M)[1:]
    assert len(blocks)==50
    for b in blocks:
        tags = []
        j = 0
        for c in unicodedata.normalize('NFC',b.replace('BOOK II','')).upper():
            if c.isalpha():
                tags.append((c,j%4))
                j+=1
            else:
                j=0
        yield tags


def encode(tags,arm):
    last = None
    t = []
    for tag in tags:
        ch = tag[0]
        if ch==last:
            t.append('D')
            last = None
        else:
            if ('V' if ch in 'AEIOUYÄÖ' else 'C')==arm:
                t.append('V')
            t.append(tag)
            last = ch
    return t


def canonical(xs):
    first = {}
    return bytes(first.setdefault(x,i) for i,x in enumerate(xs))


def audit(s,ys):
    record = json.loads((OUT/(s+'.json')).read_text())
    data = Path('generated/work_W544/'+s+'.bin').read_bytes()
    assert hashlib.sha256(data).hexdigest()==record['sha256']
    pats = [canonical(y) for y in ys]
    counts = Counter()
    z = 0
    for r,tags in enumerate(parse(s[:2]),1):
        for i in range(len(tags)):
            # Every source letter emits at least one sign. Extend past the claimed mismatch.
            width = max(data[z:z+18:2])+1
            t = encode(tags[i:i+width],s[-1])
            pattern = canonical(t[:width])
            for y,pat in zip(ys,pats):
                j,k = data[z],data[z+1]
                z+=2
                assert pattern[:j]==pat[:j] and j<=min(len(y),len(t))
                if k==255:
                    assert len(t)==j<len(y)
                    counts['short']+=1
                elif k>=253:
                    assert j==len(y) and k==253+(t[j-1]=='V')
                    counts[str(k)]+=1
                else:
                    assert k<j and pattern[j]!=pat[j] and (t[k]==t[j])!=(y[k]==y[j])
                    counts['token repeats' if t[k]==t[j] else 'glyph repeats']+=1
    assert z==len(data)
    return counts


if __name__=='__main__':
    tic = time.perf_counter()
    labels = {}
    with open('data/derived/trigrams.csv') as f:
        for row in csv.DictReader(f):
            if int(row['index'])>=2:
                labels.setdefault(row['message'],[]).append(int(row['value']))
    results = {}
    for s in ('ENV','ENC','FIV','FIC'):
        results[s]=audit(s,list(labels.values()))
        print(s,results[s],time.perf_counter()-tic,flush=True)
    (OUT/'audit.json').write_text(json.dumps(results,indent=2)+'\n')
