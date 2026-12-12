"""Finite local alias tests. Run from repository root with python3 -B."""
import sys
import json
import time
from pathlib import Path
from collections import Counter, defaultdict
from itertools import combinations
sys.path.insert(1, 'scripts/work/W495')
from common import eye, parse, rng, BOOKS
from replay import independent

OUT = Path('results/work/W522')
PAIRS = list(combinations(range(37), 2))


def save(file, obj):
    (OUT / file).write_text(json.dumps(obj, ensure_ascii=False, indent=1) + '\n')


def tags(s, k):
    n = Counter()
    ans = []
    for c in s:
        ans.append((c, n[c] % k))
        n[c] += 1
    return ans


def ties(seq):
    return {(i, j) for i, j in PAIRS if seq[i] == seq[j]}


def score(s, g, k):
    assert len(s) == len(g) == 37 and s[:9] == s[28:]
    t = tags(s, k)
    actual, implied = ties(g), ties(t)
    extra, lost = implied-actual, actual-implied
    errors = extra | lost
    train = sum(j < 28 for i, j in errors)
    potential = [j-28 for j in range(28, 37) if t[j] in t[:28]]
    # Independent test. No phase array, compare intervals directly.
    modular = {(i,j) for i,j in PAIRS if s[i] == s[j] and s.count(s[i], i, j) % k == 0}
    assert implied == modular
    assert potential == sorted({j-28 for i,j in modular if i < 28 <= j})
    def choose2(seq):
        return sum(n*(n-1)//2 for n in Counter(seq).values())
    for end, expected in [(28, train), (37, len(errors))]:
        a, b = t[:end], g[:end]
        assert choose2(a)+choose2(b)-2*choose2(zip(a,b)) == expected
    return dict(k=k, errors=len(errors), prefix_errors=train, extra=len(extra),
                lost=len(lost), potential=potential, forecast=None if train else len(potential),
                first_error=min((j for i,j in errors), default=None))


def controls():
    out = []
    for k in (2,3):
        w = 'ABCDEFGHI'
        # Internal J repeat after k steps. A shifted by k when desired.
        for forecast in (0, 1):
            mid = ('J'*(k+1)+'A'*((k-1)*forecast)).ljust(19,'K')
            s = w+mid+w
            t = tags(s,k)
            g = [t.index(v) for v in t]
            if not forecast:
                assert set(g[:9]).isdisjoint(g[28:])
            a = score(s,g,k)
            assert a['errors'] == 0 and a['forecast'] == forecast
            g[9+k] = 80
            b = score(s,g,k)
            assert b['prefix_errors'] == b['errors'] == 1 and b['forecast'] is None
            out.append([a,b])
    return out


def scan(book):
    # Every candidate is uniquely specified by its first word.
    spans = whole = 0
    hits = []
    for r, row in enumerate(book,1):
        p = 0
        starts = {}
        for j,w in enumerate(row):
            if len(w) == 9:
                if p-28 in starts:
                    whole += 1
                    i = starts[p-28]
                    if row[i] == w:
                        hits.append((r,p-28,i,' '.join(row[i:j+1])))
                starts[p] = j
            p += len(w)
        spans += max(0,p-36)
    return spans, whole, hits


def replay(book):
    spans = whole = 0
    hits = []
    for r,row in enumerate(book,1):
        s = ''.join(row)
        cuts = [i for i,c in enumerate(' '.join(row)) if c == ' ']
        positions = [0]+[v-i for i,v in enumerate(cuts)]+[len(s)]
        words = {a:i for i,(a,b) in enumerate(zip(positions,positions[1:])) if b-a == 9}
        for p in range(len(s)-36):
            spans += 1
            if p in words and p+28 in words:
                whole += 1
                if s[p:p+9] == s[p+28:p+37]:
                    hits.append((r,p,words[p],' '.join(row[words[p]:words[p+28]+1])))
    return spans, whole, hits


def run():
    start = time.monotonic()
    checks = controls()
    g = eye()
    print(list(g),sorted(ties(g)),flush=True)
    books = {lang:parse(lang) for lang in BOOKS}
    def menu(case=None):
        rows = {}
        detail = []
        for lang,book in books.items():
            if case is None:
                alt = [[w for w,line in row] for row in independent(lang)]
                assert book == alt
            else:
                rand = rng('words-'+lang,case)
                book = [row.copy() for row in book]
                for row in book:
                    rand.shuffle(row)
            result = scan(book)
            if case in (None,0,1,494,998):
                assert replay(book) == result
            spans,whole,hits = result
            rows[lang] = [spans,whole,len(hits)]
            for r,p,i,text in hits:
                for k in (2,3):
                    detail.append(dict(lang=lang,runo=r,offset=p,word=i,text=text,
                                       **score(text.replace(' ',''),g,k)))
        return rows,detail
    def stats(rows):
        return [len(rows),sum(x['prefix_errors']==0 for x in rows),
                sum(x['errors']==0 for x in rows),
                max((x['forecast'] for x in rows if not x['errors']),default=0),
                min((x['errors'] for x in rows),default=667)]
    counts, detail = menu()
    obs = stats(detail)
    print(counts, detail,obs,flush=True)
    null = []
    for case in range(999):
        totals, d = menu(case)
        null.append(stats(d)+totals['EN'][1:]+totals['FI'][1:])
    p = (1+sum(x[3]>=obs[3] for x in null))/1000
    summary = dict(p=p, seconds=time.monotonic()-start, null_totals=list(map(sum,zip(*null))),
                   empty=sum(not x[0] for x in null))
    print(summary)
    save('screen.json',dict(g=list(g),counts=counts,detail=detail,obs=obs,checks=checks,
        summary=summary,fields='tests train exact max_forecast min_errors ENwhole ENhits FIwhole FIhits',
        null=null))


if __name__ == '__main__':
    run()
