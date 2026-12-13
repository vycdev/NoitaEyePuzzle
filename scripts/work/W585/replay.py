"""Reproduce the scores by finding a divisible numerator at each possible carry."""
import csv
from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path
from random import Random
import re
from time import monotonic
import unicodedata

OUT = Path('results/work/W585')
ABC = ('ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ '+''.join(chr(i) for i in range(33,127)
                                                   if not 65<=i<=90))[:83]
ORDERS = ['142857']+sorted(''.join(x) for x in permutations('124578') if ''.join(x)!='142857')
RUN = re.compile('[A-ZÅÄÖa-z ]+')


def read():
    raw = {}
    with open('data/derived/trigrams.csv') as f:
        for record in csv.DictReader(f):
            v = raw.setdefault(record['message'],[])
            assert len(v)==int(record['index'])
            v.append(int(record['digits_base5'],5))
    chart = sorted({x for v in raw.values() for x in v[1:]})
    assert len(chart)==83 and chart[66]==66
    return raw,chart,[[chart.index(x) for x in v[2:]] for v in raw.values()]


def gen(tag,i):
    return Random(int(sha256(('W585|%s|%d'%(tag,i)).encode('ascii')).hexdigest(),16))


def shuffle(rows,tag,i):
    r = gen(tag,i)
    packet = []
    for row in rows:
        while True:
            x = list(row)
            for k in range(len(x),1,-1):
                j = r.getrandbits(k.bit_length())
                while j>=k:
                    j = r.getrandbits(k.bit_length())
                x[k-1],x[j] = x[j],x[k-1]
            if not any(a==b for a,b in zip([66]+x,x)):
                packet.append(x)
                break
    return packet


def direct(d):
    # For y=h+bt-c search q such that 83*q-y is an allowed multiple of d.
    pairs = []
    for y in range(-82,144):
        valid = [(q,ABC[(83*q-y)//d]) for q in range(10)
                 if 0<=83*q-y<=82*d and (83*q-y)%d==0]
        assert len(valid)==1
        pairs.append(valid[0])
    return pairs


MAP = {str(d):direct(d) for d in (1,2,4,5,7,8)}
CLOCKS = [[MAP[d] for d in order*23] for order in ORDERS]


def recover(rows,k,b):
    out = []
    for row in rows:
        h = 0
        chars = []
        for table,y in zip(CLOCKS[k],row):
            h,c = table[y+h]
            chars.append(c)
        out.append(''.join(chars))
    return out


def prepare(packet,b):
    return [[82+b*i-c for i,c in enumerate(v)] for v in packet]


def scores(packet,count):
    m = bytearray(count*2)
    for b in (0,1):
        prep = prepare(packet,b)
        for k in range(count):
            words = RUN.findall('|'.join(recover(prep,k,b)))
            m[2*k+b] = max(map(len,words),default=0)
    return m


def audit(rows,tag,ref,full=False):
    base = scores(rows,720)
    target = max(base[:2])
    ge = sum(max(base[k:k+2])>=target for k in range(0,len(base),2))
    hits = total = 1
    best = [(-1,None),(-1,None)]
    if full:
        assert base==bytes(sum(ref['orders'],[]))
    for j in range(199):
        shuffle_rows = shuffle(rows,tag,j)
        v = scores(shuffle_rows,720 if full else 1)
        hits += max(v[:2])>=target
        if full:
            assert sha256(v).hexdigest()==ref['digests'][j]
            assert list(v[:2])==ref['N1'][j] and max(v)==ref['overall'][j]
            total += max(v)>=max(base)
            for i,part in enumerate([v[:2],v]):
                if max(part)>best[i][0]:
                    best[i] = (max(part),(j,part.index(max(part))))
    assert ref['best']==target and ref['p']==ge/720 and ref['q']==hits/200
    assert ref['hit']==((ge<=18 and hits<=10) or (ge<=36 and hits<=5))
    if full:
        assert ref['global_tail']==total/200
        other = base.index(max(base[2:]),2)
        (j,n),(r,w) = [p for _,p in best]
        assert ref['selected']==[other//2,j,r,w//2]
        for key,data,index in [(ref['printed'][0],rows,0),(ref['printed'][1],rows,1),
                               (ref['digit_null'],rows,other),(ref['N1_null'],shuffle(rows,tag,j),n),
                               (ref['global_null'],shuffle(rows,tag,r),w)]:
            k,b = divmod(index,2)
            assert key==dict(rows=recover(prepare(data,b),k,b),order=ORDERS[k],b=b)


def books():
    for tag in ['english_pg5186','finnish_pg7000']:
        s = Path(f'data/reference_texts/kalevala_{tag}.txt').read_text(encoding='utf-8-sig')
        if tag.startswith('e'):
            parts = re.split(r'(?m)^RUNE [IVXL]+\.[ \t]*$',s.split('\nEPILOGUE\n')[0])[1:]
            parts = [x.lstrip().split('\n',1)[1] for x in parts]
        else:
            parts = re.split(r'(?m)^ {2,4}[A-ZÄÖÅ][a-zäöå]+ runo[ \t]*$',
                             s.split('\n*** END OF THE PROJECT GUTENBERG')[0])[1:]
        assert len(parts)==50
        yield [[ABC.index(c) for c in unicodedata.normalize('NFC',p).upper()
                if c in ABC[:26 if tag.startswith('e') else 29]] for p in parts]


def planted(rows,i,texts):
    source = texts[i//2%2][i]
    rnd = gen('plant',i)
    out = []
    for row in rows:
        pos = rnd.randrange(len(source)//2)
        h = 0
        v = [66]
        for t in range(len(row)):
            while True:
                z = h+int('142857'[t%6])*source[pos]+t*(i%2)
                pos += 1
                if z%83!=v[-1]:
                    break
            v.append(z%83)
            h = z//83
        out.append(v[1:])
    return out


def main():
    start = monotonic()
    report = json.loads((OUT/'trial.json').read_text())
    raw,chart,rows = read()
    for entry in report['eye']['printed']:
        for orig,plain in zip(raw.values(),entry['rows']):
            h = 0
            actual = [orig[0],66]
            for t,x in enumerate(plain):
                z = int(entry['order'][t%6])*ABC.index(x)+h+t*entry['b']
                h,c = divmod(z,83)
                actual.append(chart[c])
            assert orig==actual
    audit(rows,'E',report['eye'],True)
    texts = list(books())
    for i in range(24):
        audit(planted(rows,i,texts),f'plant-{i}',report['plant'][i])
        audit(shuffle(rows,'negative',i),f'negative-{i}',report['negative'][i])
    (OUT/'replay.json').write_text(json.dumps(dict(seconds=monotonic()-start,
        framed_cells=2072,eye_and_N1_scores=1440*200,calibration_scores=48*(1440+398)))+'\n')


if __name__=='__main__':
    main()
