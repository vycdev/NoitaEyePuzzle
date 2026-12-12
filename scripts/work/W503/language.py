"""Fixed bilingual join diagnostic. No Eye access until calibration ends."""
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import random
import time
import unicodedata

import joins
import maze as m


def verse(lang):
    en = lang=='EN'
    name = 'english_pg5186' if en else 'finnish_pg7000'
    cuts = ([1238,1516,1950,2645,3272,3559,3831,4260,4570,5195,5787] if en else
            [95,447,831,1418,1943,2190,2430,2804,3092,3684,4200])
    rows = Path(f'data/reference_texts/kalevala_{name}.txt').read_text().splitlines()
    runes = []
    for a,b in zip(cuts,cuts[1:]):
        assert rows[a-1].startswith('RUNE ') if en else rows[a-1].endswith(' runo')
        raw = ' '.join(rows[a+int(en):b-1])
        txt = unicodedata.normalize('NFC',raw).upper()
        runes.append(' '.join(''.join(c for c in txt if c in m.ABC[:30]).split()))
    bank = {r[i:i+5] for r in runes[:5] for i in range(len(r)-4)}
    hold = ' '.join(runes[5:])
    assert len(hold)>=sum(m.SIZES)*24
    return bank,hold


@lru_cache(None)
def exclusive(n,a,b):
    def index(r):
        route = m.path(n,r[:-1])
        dest = [route.index(i) for i in range(n)]
        return {tuple(dest[i:i+5]):i for i in range(n-4)}
    x,y = index(a),index(b)
    return [x[k] for k in x.keys()-y.keys()]


def margins(data,bank):
    result = {}
    for a in m.MENU:
        row = []
        for i,s in enumerate(data[a]):
            values = []
            for b in m.MENU:
                if a==b or a[-1]!=b[-1]:
                    continue
                q = data[b][i]
                n = len(s)
                x = sum(s[j:j+5] in bank for j in exclusive(n,a,b))
                y = sum(q[j:j+5] in bank for j in exclusive(n,b,a))
                values.append(x-y)
            row.append(min(values))
        result[a] = row
    return result


def direct(data,bank):
    totals = {a:[sum(s[i:i+5] in bank for i in range(len(s)-4)) for s in rows]
              for a,rows in data.items()}
    return {a:[v-max(totals[b][i] for b in m.MENU if b!=a and a[-1]==b[-1])
               for i,v in enumerate(values)] for a,values in totals.items()}


def evaluate(data,bank):
    differences = margins(data,bank)
    assert differences==direct(data,bank)
    return {a:sorted(row,reverse=True)[2] for a,row in differences.items()}


def readings(rows):
    return {a:[joins.read(row,a) for row in rows] for a in m.MENU}


def controls(lang,bank,hold):
    counts = {a:[0,0,0] for a in m.MENU}
    for case in range(1,25):
        rng = random.Random(int(hashlib.sha256(f'W503|{lang}|{case}'.encode()).hexdigest(),16))
        original,negative = [],[]
        for n in m.SIZES:
            p = [m.ABC.index(c) for c in hold[:n]]
            hold = hold[n:]
            original.append(p)
            t = p.copy()
            rng.shuffle(t)
            negative.append(t)
        for a in m.MENU:
            for j,source in enumerate([original,negative]):
                data = readings([m.replay(p,a) for p in source])
                assert data[a]==[''.join(m.ABC[v] for v in p) for p in source]
                score = evaluate(data,bank)
                counts[a][j] += score[a]>0
                if j==0:
                    counts[a][2] += any(v>0 for b,v in score.items() if b!=a and b[-1]==a[-1])
    return counts


def main():
    start = time.perf_counter()
    cal,banks = {},{}
    for lang in ('EN','FI'):
        bank,hold = verse(lang)
        banks[lang] = bank
        cal[lang] = controls(lang,bank,hold)
        print(lang,len(bank),len(hold),cal[lang],flush=True)
    data = joins.packet()
    actual = readings(data)
    scores = {lg:evaluate(actual,bank) for lg,bank in banks.items()}
    best = max(v for d in scores.values() for v in d.values())
    hist = {}
    for case in range(1,1000):
        rows = readings(list(joins.shuffled(data,'H24',case,23)))
        value = max(v for bank in banks.values() for v in evaluate(rows,bank).values())
        hist[value] = hist.get(value,0)+1
    tail = (1+sum(n for v,n in hist.items() if v>=best))/1000
    out = dict(calibration=cal,word_counts={lg:len(bank) for lg,bank in banks.items()},
               actual=scores,panels={lg:margins(actual,bank) for lg,bank in banks.items()},
               null=hist,p=tail,seconds=time.perf_counter()-start)
    print(out)
    (m.OUT/'language.json').write_text(json.dumps(out,indent=1)+'\n')


if __name__=='__main__':
    main()
