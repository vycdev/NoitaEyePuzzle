"""Independent letter-ID parser, full minus interior audit, no primary imports."""
from pathlib import Path
import hashlib
import itertools
import json
import math
import random
import sys
import time
import unicodedata

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'W578'))
from audit_train import subtract, words, reorder, ref, evaluate, choose_for
from audit_rank import model

OUT = Path('results/work/W600')
L = ref.LENS
FIX = json.loads(Path('results/work/W578/train.json').read_text())['FI']


def load():
    with open('data/raw/gutenberg_45046_finnish.txt',encoding='utf-8-sig') as f:
        lines = list(f)
    chars, ids = [], []
    k, gap = -1, True
    for i,line in enumerate(lines):
        if not len(lines)//10 <= i < len(lines)*9//10:
            continue
        for c in unicodedata.normalize('NFC',line).upper():
            if c.isalpha():
                k += gap
                chars.append(unicodedata.normalize('NFD',c)[0])
                ids.append(k)
                gap = False
            else:
                gap = True
    return ''.join(chars),ids


def choose(arm,i):
    g = random.Random(int(hashlib.sha256(('W600|%s|%d'%(arm,i)).encode()).hexdigest(),16))
    def take(n):
        while True:
            x = g.getrandbits(n.bit_length())
            if x<n:
                return x
    return take


def parts(source,x,n):
    s,ids = source
    w = words(s[x:x+n],ids[x:x+n])
    l = [w.pop(0)] if x and ids[x-1]==ids[x] else []
    r = [w.pop()] if x+n<len(s) and ids[x+n]==ids[x+n-1] else []
    return l,w,r


def rearrange(bags,take,arm):
    result = []
    for left,w,right in bags:
        if arm=='word':
            mid = reorder(w,take)
        elif arm in ('pair','legacy'):
            stop = len(w) if arm=='legacy' else 2*(len(w)//2)
            mid = sum(reorder([w[i:i+2] for i in range(0,stop,2)],take),[]) + w[stop:]
        elif arm=='reverse':
            mid = w[::-1]
        else:
            assert arm=='original'
            mid = w
        result.append(left+mid+right)
    return result


def fixture(book,models):
    for cal,n in [(True,256),(False,512)]:
        data = []
        for i in range(n):
            take = choose_for('traincal-FI' if cal else 'traintest-FI',i)
            src = book[17+take(9) if cal else 26+take(25)]
            bags = [parts(src,take(len(src[0])-k+1),k) for k in L]
            arms = ['original'] if cal else ['original','word','reverse','legacy']
            data.append([evaluate(rearrange(bags,take,a),models,29) for a in arms])
        if cal:
            cuts = [sum(sorted(v[0][j] for v in data)[25:27])/2 for j in range(3)]
            assert max(abs(a-b) for a,b in zip(cuts,FIX['cutoffs']))<1e-10
        else:
            totals = [sum(v[a][k]>=c for v in data) for k,c in enumerate(cuts) for a in range(4)]
            assert totals==FIX['counts']
    return dict(cuts=cuts,counts=totals)


def trial(src,total,models,i,row):
    starts,count,means,ranks,sig = row
    take = choose('main',i)
    x = [take(len(src[0])+1-n) for n in L]
    assert x==starts
    bags = [parts(src,u,n) for u,n in zip(x,L)]
    packets = [rearrange(bags,take,a) for a in ['original','word','pair']]
    values = [evaluate(p,models,29)[2] for p in packets]
    delta = max(abs(a-b) for a,b in zip(values,means))
    assert delta<1e-10
    cut = FIX['cutoffs'][2]
    assert [v>=cut for v in values]==[v>=cut for v in means]
    n = 0
    for u,k in zip(x,L):
        ids = src[1][u:u+k]
        n += sum(a!=b for a,b in zip(ids,ids[3:]))
    assert count==n
    inside = sum(total(w) for panel in packets[0] for w in panel)
    scores = [sum(total(''.join(panel)) for panel in p)-inside for p in packets]
    for _ in range(199):
        scores.append(sum(total(''.join(l)+ref.mix(w,take)+''.join(r)) for l,w,r in bags)-inside)
    assert hashlib.sha256(str(scores).encode()).hexdigest()==sig
    refs = sorted(scores[3:], reverse=True)
    assert [200-sum(v>r for r in refs) for v in scores[:3]]==ranks
    return delta, tuple([v>=cut for v in values]+[v>refs[9] for v in scores[:3]])


def check(summary, rows):
    assert len(rows)==summary['n']
    assert list(map(sum,zip(*rows)))==summary['calls']
    for label,idx in [('GD',[(0,3),(1,4),(2,5)]),
                      ('intact_disrupted',[(0,1),(0,2),(3,4),(3,5)])]:
        for (u,v),freq in zip(idx,summary[label]):
            assert [sum(2*r[u]+r[v]==h for r in rows) for h in range(3,-1,-1)]==freq


if __name__=='__main__':
    t = time.monotonic()
    src = load()
    book = ref.parse('FI')
    pooled = ref.Model(book,29)
    models = [(pooled.cost,pooled.back)]+subtract(book,'FI',29)
    fix = fixture(book,models)
    total = model(book,29)
    data = json.loads((OUT/'packets.json').read_text())
    receipt = json.loads((OUT/'primary.json').read_text())
    assert len(data)==512 and len(src[0])==receipt['letters'] and src[1][-1]+1==receipt['tokens']
    errors,calls = zip(*(trial(src,total,models,i,row) for i,row in enumerate(data)))
    check(receipt['summary'],calls)
    for k,n in enumerate(L):
        bounds = [math.ceil(j*(len(src[0])-n+1)/4) for j in range(5)]
        for q,(lo,hi) in enumerate(zip(bounds,bounds[1:])):
            check(receipt['by_start'][k][q],[c for row,c in zip(data,calls) if lo<=row[0][k]<hi])
    result = dict(fixture=fix,integer_scores=len(data)*202,contrast_scores=len(data)*3,
                  max_error=max(errors),seconds=time.monotonic()-t)
    print(result)
    (OUT/'recount.json').write_text(json.dumps(result)+'\n')
