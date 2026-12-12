"""Numerical sensitivity only. One complete null menu per synthetic case."""
import json
import subprocess
from time import perf_counter
import trial as t

LENS = [n-1 for n in t.base558.LENS]
BOOKS = list(t.base558.verse())


def plant(i):
    condition,language,r = i//16,i//8%2,i%8
    rd = t.rng('Plant',i)
    text = BOOKS[language]
    enc = t.matrix(135,t.M[r],enc=True)
    rows = []
    for j,n in enumerate(LENS):
        size = [n,24,24,66,0][condition] if not condition or j in (0,3,8) else 0
        start = [0,0,66,n-66,0][condition]
        for _ in range(10000):
            p = rd.choices(range(83),k=n)
            if size:
                pos = rd.randrange(len(text)-size+1)
                p[start:start+size] = text[pos:pos+size]
            c = t.transform(p,t.M[r],enc=True)
            if t.base558.legal(c):
                assert t.apply(enc,p)==c and t.transform(c,t.M[r])==p
                rows.append(c)
                break
        else:
            raise RuntimeError(i)
    return rows


def compare(i):
    rows = plant(i)
    packets = [(t.D,rows)]
    for j in range(199):
        rd = t.rng(f'N1-{i}',j)
        packets.append((t.D,[t.base558.shuffled(c,rd) for c in rows]))
    packets.extend((d,rows) for d in t.rng(f'Delay-{i}',0).sample(t.PAIRS,199))
    header = LENS+[int(x in t.L) for x in range(83)]
    data = [' '.join(map(str,header))]
    for d,xx in packets:
        data.append(' '.join(map(str,[*d,*sum(xx,[])])))
    out = subprocess.check_output(['generated/work_W564/power'],text=True,input='\n'.join(data)+'\n')
    scores = [list(map(int,line.split())) for line in out.splitlines()]
    assert len(scores)==399 and all(len(row)==8 for row in scores)
    for k in [0,1,100,199,200,299,398]:
        d,xx = packets[k]
        assert [row[0] for row in t.score(xx,d)]==scores[k]
    val = max(scores[0])
    counts = [sum(max(v)>=val for v in group) for group in [scores[1:200],scores[200:]]]
    low,high = sorted(counts)
    return dict(observed=val, correct=scores[0][i%8]==val,unique=scores[0].count(val)==1,
                tails=counts,delay_ties=sum(max(v)==val for v in scores[200:]),
                passed=(low+1<=5 and high+1<=10))


if __name__=='__main__':
    start = perf_counter()
    results = []
    for cond in range(5):
        group = [compare(i) for i in range(16*cond,16*cond+16)]
        for block in (group[:8],group[8:]):
            print(cond,sum(v['correct'] and v['unique'] for v in block),
                  sum(v['passed'] for v in block),[v['delay_ties'] for v in block],
                  [v['tails'] for v in block],flush=True)
        results += group
    seconds = perf_counter()-start
    print(seconds)
    (t.DEST/'power.json').write_text(json.dumps(dict(metrics=results,seconds=seconds))+'\n')
