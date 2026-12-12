"""Secondary rank convention. Run after screen and audit."""
import json
import time
from screen import A, B, ARMS, OUT, INVERSE, data, books, score, shuffled
from audit import control, run, KEY, carrier

start = time.perf_counter()
raw, chart, rows = data()
assert carrier()==(raw,chart)
marker = chart.index(66)


def decode(row, arm):
    u,v,f = ARMS[arm]
    assert f
    prev = acc = 0
    text = []
    for i,x in enumerate(row):
        acc += A.index(u[i%len(u)])
        text.append(A[(INVERSE[x]-acc-A.index(v[i%len(v)])-prev)%83])
        prev = INVERSE[x]
    return ''.join(text)


def replay(text,arm):
    result = []
    position = 0
    for i,c in enumerate(text):
        if arm==1:
            delta = 32*(i//3)+(4,28,32)[i%3]+(10,13,14,22,4,17)[i%6]
        elif arm==3:
            delta = 80*(i//6)+(10,23,37,59,63,80)[i%6]+(4,24,4)[i%3]
        else:
            delta = ord('TREBLEEYEKNOWER'[i%15])-65
        position += A.index(c)+delta
        result.append(A.index(KEY[position%83]))
    return result


def evaluate(packet, actual=False):
    for arm in (1,3,5):
        texts = []
        for i,row in enumerate(packet):
            text = decode(row,arm)
            out = replay(text,arm)
            assert out==row
            if actual:
                assert [raw[i][0],66]+[chart[j] for j in out]==raw[i]
                for j,x in enumerate(row):
                    changed = row.copy()
                    changed[j] = (x+1)%83
                    delta = INVERSE[changed[j]]-INVERSE[x]
                    effect = [0]*len(row)
                    effect[j:j+2] = [delta%83,(-delta)%83]
                    assert [ (A.index(b)-A.index(a))%83 for a,b in
                             zip(text,decode(changed,arm))]==effect[:len(row)]
            texts.append(text)
        assert score(texts)==run(texts)
        n,i,j = run(texts)
        yield dict(arm=arm,n=n,panel=-i,start=-j,text=texts)


for arm in (1,3,5):
    for book in books():
        assert decode(replay(book,arm),arm)==book
    for q in range(83):
        row = [(q+i)%83 for i in range(135)]
        assert replay(decode(row,arm),arm)==row
        text = ''.join(A[j] for j in row)
        assert decode(replay(text,arm),arm)==text

primary = json.loads((OUT/'screen.json').read_text())
actual = list(evaluate(rows,True))
obs = max(r['n'] for r in primary['eyes']+actual)
print([r['n'] for r in actual],obs)
report = {'eyes':actual}
for mode in ('N','labels'):
    past = primary if mode=='N' else json.loads((OUT/'labels.json').read_text())
    matrix = []
    strongest = None
    for case in range(1,200):
        packet = control(rows,marker,mode,case)
        if mode=='N':
            assert list(shuffled(rows,marker,case))==packet
        results = list(evaluate(packet))
        matrix.append([r['n'] for r in results])
        for r in results:
            if strongest is None or r['n']>strongest['n']:
                strongest = dict(case=case,**r)
    best = max([past['best'],strongest],key=lambda r:(r['n'],-r['case']))
    tail = sum(max(a+b)>=obs for a,b in zip(past['null'],matrix))
    print(mode,tail,best['case'],best['n'],best==past['best'])
    report[mode] = dict(null=matrix,best_new=strongest,tail=tail)
(OUT/'position.json').write_text(json.dumps(report,ensure_ascii=False)+'\n')
print(time.perf_counter()-start)
