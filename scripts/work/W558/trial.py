"""Batch 27 literal screen. Run from repository root with python3 -B."""
import csv, hashlib, json, random, re, sys, time, unicodedata
from collections import Counter
from pathlib import Path
from itertools import product

sys.path[1:1] = ['scripts', 'scripts/work/W060']
import corpus
from solver import ALPHABET as A

DEST = Path('results/work/W558')
KEYS = ['GEORGEMELONS', 'GEORGE MELONS']
LENS = [98,102,117,101,136,123,118,119,113]
PAT = re.compile('[A-ZÅÄÖa-z ]+')
assert len(A) == len(set(A)) == 83


def packet():
    m = corpus.load()
    with open('data/derived/trigrams.csv') as f:
        rows = iter(csv.DictReader(f))
        raw = []
        for name, length in zip(corpus.NAMES, LENS):
            msg = m[name]
            physical = msg['rows']
            assert '5'.join(''.join(map(str,row)) for row in physical) + '5' == msg['rendered_stream']
            tri = corpus.triangles(physical)
            assert tri == msg['trigrams'] and len(tri) == length+1
            v = []
            for t in tri:
                r = next(rows)
                i = t['index']
                down = i % 2
                # Independent extraction by pair-local ordinal in CSV
                p = int(r['row_pair'])
                if not i or p != prev:
                    start = i
                prev = p
                a,b = physical[2*p:2*p+2]
                j = 3*((i-start)//2)
                d = [b[j+2],b[j+1],a[j+2]] if down else [a[j],a[j+1],b[j]]
                assert (name,i,p,t['type'],d) == (r['message'],int(r['index']),t['row_pair'],r['type'],list(map(int,r['digits_base5'])))
                assert d == t['digits'] and int(r['digits_base5'],5) == int(r['value']) == t['value']
                v.append(t['value'])
            assert v == msg['values'] and v[1] == 66
            raw.append(v)
        assert next(rows,None) is None
    chart = sorted({x for v in raw for x in v[1:]})
    assert len(chart)==83 and chart[66]==66
    return raw, chart, [[chart.index(x) for x in v[2:]] for v in raw]


def seed(arm,i):
    return random.Random(int.from_bytes(hashlib.sha256(f'W558|{arm}|{i}'.encode()).digest(),'big'))


def legal(x):
    return all(a!=b for a,b in zip([66]+x,x))


def shuffled(x,rng):
    while True:
        y=x.copy()
        rng.shuffle(y)
        if legal(y):
            return y


def menu(keys):
    return list(product(keys,('front','back'),(False,True)))


def cipher(x,key,end,rotate,encrypt=False,static=False):
    k = list(map(A.index,key))
    d = list(dict.fromkeys(k+list(range(83))))
    y = []
    for t,u in enumerate(x):
        z = k[t%len(k)]
        c = d[(u+z)%83] if encrypt else u
        y.append(c if encrypt else (d.index(c)-z)%83)
        if not static:
            d.remove(c)
            d.insert(0 if end=='front' else 82,c)
            if rotate:
                d=d[z:]+d[:z]
    return y


def inverse(x,key,end,rotate,encrypt=False):
    # Each entry maps label -> position. No ordered deck.
    order = sorted(range(83),key=lambda j: key.find(A[j]) if A[j] in key else 100+j)
    pos = [order.index(i) for i in range(83)]
    y=[]
    for u,ch in zip(x,key*(len(x)//len(key)+1)):
        z=A.index(ch)
        if encrypt:
            j=(u+z)%83
            y.append(pos.index(j))
        else:
            j=pos[u]
            y.append((j-z)%83)
        if end=='front':
            pos=[0 if p==j else p+(p<j) for p in pos]
        else:
            pos=[82 if p==j else p-(p>j) for p in pos]
        if rotate:
            pos=[(p-z)%83 for p in pos]
    return y


def verse():
    for edition,start in [('english_pg5186',1242),('finnish_pg7000',98)]:
        lines=Path(f'data/reference_texts/kalevala_{edition}.txt').read_text().splitlines()
        text=unicodedata.normalize('NFC',''.join(lines[start-1:start+300])).upper()
        yield [A.index(ch) for ch in text if ch.isalpha()]


def damage(x,t):
    y=x.copy()
    y[t]=next((x[t]+i)%83 for i in range(1,83) if (x[t]+i)%83 not in [x[t-1] if t else 66,*x[t+1:t+2]])
    return y


def controls():
    counts=Counter()
    for setting in menu(KEYS):
        for p in [list(range(83)),*verse()]:
            if len(p)>83:
                p=next(p[i:i+135] for i in range(len(p)-134) if legal(cipher(p[i:i+135],*setting,encrypt=True)))
            c=cipher(p,*setting,encrypt=True)
            assert inverse(p,*setting,encrypt=True)==c
            assert cipher(c,*setting)==inverse(c,*setting)==p
            for t in [0,len(setting[0]),len(p)-1]:
                bad=damage(c,t)
                q=inverse(bad,*setting)
                assert q==cipher(bad,*setting) and q[:t]==p[:t] and q[t]!=p[t]
                assert inverse(p,*setting,encrypt=True)!=bad
                counts['corrupt']+=1
            counts['plants']+=1
            counts['ranks']+=len(p)
    return counts


def render(p):
    return ''.join(A[i] for i in p)


def evaluate(xs,keys,actual=None):
    outputs=[]
    scores=[]
    changes=[]
    for setting in menu(keys):
        texts=[]
        div=[]
        for i,x in enumerate(xs):
            p=cipher(x,*setting)
            texts.append(render(p))
            if actual:
                raw,chart=actual
                assert p==inverse(x,*setting)
                y=inverse(p,*setting,encrypt=True)
                assert y==x and raw[i][:2]+[chart[j] for j in y]==raw[i]
                static=cipher(x,*setting,static=True)
                div.append(next((j for j,(a,b) in enumerate(zip(p,static)) if a!=b),None))
        hits=[(len(m[0]),i,m.start(),m[0]) for i,s in enumerate(texts) for m in PAT.finditer(s)]
        scores.append(max(hits,key=lambda h:h[0]))
        outputs.append(texts)
        changes.append(div)
    best=max(range(len(scores)),key=lambda i:scores[i][0])
    return dict(keys=keys,best=best,score=scores[best][0],runs=scores,changes=changes if actual else None),outputs


def show(label,setting,texts):
    print(label,setting)
    for name,s in zip(corpus.NAMES,texts):
        print(name,'|'+s+'|')


def main():
    start=time.monotonic()
    checks=controls()
    raw,chart,xs=packet()
    assert all(map(legal,xs))
    actual,out=evaluate(xs,KEYS,(raw,chart))
    report=dict(checks=checks,actual=actual,plaintext=out)
    print(checks,actual)
    for setting,texts in zip(menu(KEYS),out):
        show('eye',setting,texts)
    for arm in ['N1','Keyword']:
        records=[]
        strongest=None
        for i in range(199):
            rng=seed(arm,i)
            keys=KEYS if arm=='N1' else [''.join(rng.sample(k,len(k))) for k in KEYS]
            data=[shuffled(x,rng) for x in xs] if arm=='N1' else xs
            rec,output=evaluate(data,keys)
            records.append(rec)
            j=rec['best']
            if strongest is None or rec['score']>strongest[0][0]:
                strongest=((rec['score'],i,j),output[j])
        scores=[r['score'] for r in records]
        n=sum(s>=actual['score'] for s in scores)
        print(arm,Counter(scores),n,(n+1)/200)
        (_,case,best),texts=strongest
        show((arm,case),menu(records[case]['keys'])[best],texts)
        report[arm]=dict(records=records,top=strongest,ge=n)
    report['seconds']=time.monotonic()-start
    print(report['seconds'])
    (DEST/'screen.json').write_text(json.dumps(report,ensure_ascii=False)+'\n')

if __name__=='__main__':
    main()
