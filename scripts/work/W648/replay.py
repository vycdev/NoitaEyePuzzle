"""Independent CSV, source, sliding bijection and first-line mask audit."""
import csv, json, time, unicodedata
from pathlib import Path
from collections import Counter
from itertools import product

OUT = Path('results/work/W648')
K = Path('data/reference_texts/kalevala_finnish_pg7000.txt')


def load():
    raw = {}
    with open('data/derived/trigrams.csv') as f:
        for record in csv.DictReader(f):
            key = record['message'][0].upper()+record['message'][-1]
            v = raw.setdefault(key,[])
            assert len(v)==int(record['index'])
            v.append(int(record['digits_base5'],5))
    chart = sorted({c for v in raw.values() for c in v[1:]})
    assert len(chart)==83
    assert all(v[1]==66 for v in raw.values())
    return {key:[chart.index(c) for c in v[2:]] for key,v in raw.items()}


def lines():
    text = unicodedata.normalize('NFC',K.read_text()).upper().splitlines()
    start,stop = [next(i for i,s in enumerate(text) if s.strip()==h)
                  for h in ('KAHDEKSAS RUNO','YHDEKSÄS RUNO')]
    return {i+1:''.join(c if c.isalpha() else ' ' for c in text[i]).split()
            for i in range(start+1,stop) if text[i].strip()}


def parts(line):
    return [(c,i!=0 and i+1!=len(w) and c in 'AEIOUYÄÖÅ')
            for w in line for i,c in enumerate(w)]


def flag(text):
    result = ''
    for i,c in enumerate(text):
        n = 1
        while n<=i and text[i-n]==c:
            n+=1
        result += c if n%2 else c.lower()
    return result


def prefix(x,row,a):
    f,b = {},{}
    for k,c in enumerate(x):
        d = row[a+k]
        if f.setdefault(c,d)!=d or b.setdefault(d,c)!=c:
            return k
    return len(x)


def verify():
    started = time.perf_counter()
    rows,words = load(),lines()
    s,v = [json.loads((OUT/(name+'.json')).read_text()) for name in ('screen','variants')]
    rivals = []
    checked = 0
    assert not s['hits']
    for pos,n in enumerate(list(words)[:-2]):
        group = [parts(words[i]) for i in list(words)[pos:pos+3]]
        for form in ('full','short'):
            txt = [''.join(c for c,opt in line if not opt or form=='full') for line in group]
            x = flag(''.join(txt))
            f = [j for j in range(len(txt[0]),len(x)) if x[j] in x[:len(txt[0])]]
            h = Counter()
            ties = []
            best = -1
            for name,row in rows.items():
                for a in range(len(row)-len(x)+1):
                    k = prefix(x,row,a)
                    h[k]+=1
                    if k>best:
                        ties = []
                        best = k
                    if k==best:
                        ties.append([name,a+1])
            assert best<len(x)
            checked += sum(h.values())
            if n in (2984,2985):
                t, = [t for t in s['targets'] if t['file']==n and t['form']==form]
                assert t['lines']==txt and t['tokens']==x and t['forecast']==f
                assert h=={int(i):j for i,j in t['prefix_counts'].items()}
                assert ties==[w[:2] for w in t['ties']]
                for name,a,i,j,conflict in t['ties']:
                    y = rows[name][a-1:]
                    assert conflict==[x[i],x[j],y[i],y[j]] and (x[i]==x[j])!=(y[i]==y[j])
            else:
                rivals.append([n,form,len(x),len(f),sum(h.values()),best,h[len(x)]])
        if n in (2984,2985):
            # Enumerate all first-line masks. The shortest legal remainder
            # suffices for a prefix contradiction, including at the right edge.
            r = v[str(n)]
            length_counts = Counter({0:1})
            for line in group:
                for c,opt in line:
                    nxt = Counter({k+1:w for k,w in length_counts.items()})
                    if opt:
                        nxt.update(length_counts)
                    length_counts = nxt
            assert sum(max(0,len(row)-k+1)*w for k,w in length_counts.items()
                       for row in rows.values())==r['total']
            tail = sum(not opt for line in group[1:] for _,opt in line)
            peak = -1
            for bits in product([0,1],repeat=sum(opt for _,opt in group[0])):
                stream = iter(bits)
                x = flag(''.join(c for c,opt in group[0] if not opt or next(stream)))
                for row in rows.values():
                    for a in range(len(row)-len(x)-tail+1):
                        k = prefix(x,row,a)
                        assert k<len(x)
                        peak = max(peak,k)
            assert peak==r['best'] and not r['first'] and not r['hits']
    assert rivals==s['rivals']
    print(len(words),checked,time.perf_counter()-started)


if __name__=='__main__':
    verify()
