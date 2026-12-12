"""Fresh panel-count matching with a controlled interleaving twin."""
import json, sys
from collections import Counter, defaultdict
from source import BOOK, Book, FREE, L, MASK, OUT, TMP, encode, rng, write_case
from check import stats

def bins(book):
    s,p = book.streams['W']
    v = [0]
    for c in s:
        v.append(v[-1]+c.isdigit())
    out = []
    for n,d in zip(L,book.bins):
        w = defaultdict(list)
        for i,j in enumerate(p):
            w[v[j+n]-v[j]].append(i)
        m = {k:min(len(a),len(d[k])) for k,a in w.items() if k in d}
        out.append((w,d,m))
    return out

def draw(book,panels,r):
    a,b = [],[]
    for w,d,m in panels:
        x = r.randrange(sum(m.values()))
        for k,t in m.items():
            if x<t:
                a.append(r.choice(w[k]))
                b.append(r.choice(d[k]))
                break
            x-=t
    assert len(a)==len(b)==9
    return a,b,[book.windows('W',a),book.windows('D',b)]

def twin(packet,special,r):
    result = []
    worst = 0
    for row,runs in zip(packet,MASK):
        z = row.copy()
        for l,h in runs:
            v = row[l:h]
            old = [x for x in v if x not in special]
            labels = [x for x in v if x in special]
            for t in range(1,100001):
                r.shuffle(labels)
                a,b = iter(labels),iter(old)
                pos = set(r.sample(range(l,h),len(labels)))
                z[l:h] = [next(a) if j in pos else next(b) for j in range(l,h)]
                if all(x!=y for x,y in zip(z,z[1:])):
                    worst=max(worst,t)
                    break
            else:
                raise RuntimeError('interleaving cap')
            assert Counter(z[l:h])==Counter(v)
            assert [x for x in z[l:h] if x not in special]==old
        assert all(z[j]==c or j in FREE[len(result)] for j,c in enumerate(row))
        result.append(z)
    return result,worst

def generate_matched():
    res = {}
    with (TMP/'matched.in').open('w') as f:
        for lang in BOOK:
            book = Book(lang)
            panels = bins(book)
            cases = []
            for i in range(24):
                a,b,raw = draw(book,panels,rng(lang+'common',i))
                meta = dict(a=a,b=b)
                for mode in ['cycle','iid']:
                    arm = lang+mode
                    key,(w,d) = encode(book,rng(arm,i),raw,mode)
                    special = key['reserved']
                    t,worst = twin(w,special,rng(arm+'twin',i))
                    def counts(rows):
                        return [sum(c in special for c in row) for row in rows]
                    assert counts(w)==counts(d)==counts(t)
                    meta[mode]=dict(special=special,hits=counts(w),worst=worst)
                    for suffix,p in zip('WDT',[w,d,t]):
                        write_case(f,arm+suffix,i,p)
                cases.append(meta)
            res[lang]=dict(overlap=[sum(m.values())/book.starts for w,d,m in panels],cases=cases)
    (OUT/'matched.json').write_text(json.dumps(res)+'\n')

def evaluate():
    meta = json.loads((OUT/'matched.json').read_text())
    for stem in ['matched','late_matched']:
        for name,cases in stats(stem).items():
            print(stem,name,'eligible, calls, total true ranks among calls, exact selections',
                  sum(z['te'][0]>=10 for z in cases),sum(z['call'] for z in cases),
                  sum(len(set(z['picked'])&set(meta[name[:2]]['cases'][i][name[2:-1]]['special'][:6]))
                      for i,z in enumerate(cases) if z['call']),
                  sum(set(z['picked'])==set(meta[name[:2]]['cases'][i][name[2:-1]]['special'][:6])
                      for i,z in enumerate(cases)))

if __name__=='__main__':
    if sys.argv[1]=='generate':
        generate_matched()
    else:
        evaluate()
