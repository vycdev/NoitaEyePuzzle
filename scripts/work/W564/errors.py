"""One/two arbitrary wire substitution robustness. No correction is retained."""
import json
from itertools import product,combinations
from time import perf_counter
import subprocess
from columns import BANKS,t


def case(x,rule):
    h = t.matrix(len(x),rule)
    return [len(x),int(rule[0]=='P'),*rule[1:],*x,*t.apply(h,x),*h[2]]


def tiny_cost(x,rule,lo,bank):
    # Enumerate modified inputs themselves instead of using impulses.
    for cost in range(3):
        for js in combinations(range(len(x)),cost):
            for vals in product(range(83),repeat=cost):
                y = x[:]
                for j,v in zip(js,vals):
                    y[j] = v
                if all(z in bank for z in t.transform(y,rule)[lo:]):
                    return cost
    return 3


def inputs():
    for bank in BANKS[1:]:
        yield [len(bank),*bank]
    yield [8,16,72]
    texts = list(t.base558.verse())
    for i,rule in enumerate(t.M):
        rd = t.rng('TinyError',i)
        x = rd.sample(range(83),7)
        yield case(x,rule)
        for bank in BANKS[1:]:
            yield [i%2,tiny_cost(x,rule,i%2,bank)]
    for i,rule in enumerate(t.M):
        for text in texts:
            rd = t.rng('TwoErrors',i)
            for k in range(len(text)-134):
                x = t.transform(text[k:k+135],rule,enc=True)
                if t.base558.legal(x):
                    break
            for j in [rd.randrange(33),rd.randrange(66,135)]:
                x[j] = rd.choice(sorted(set(range(83))-{x[j],x[j-1] if j else 66,*x[j+1:j+2]}))
            assert t.base558.legal(x)
            yield case(x,rule)
    for rule in t.M:
        for x in t.base558.packet()[2]:
            yield case(x,rule)


if __name__=='__main__':
    start = perf_counter()
    data = '\n'.join(' '.join(map(str,row)) for row in inputs())+'\n'
    out = subprocess.check_output(['generated/work_W564/errors'],input=data,text=True)
    metrics = [list(map(int,row.split())) for row in out.splitlines()]
    assert len(metrics)==72 and all(len(row)==4 for row in metrics)
    for i in range(8):
        group = metrics[9*i:9*i+9]
        print(t.M[i],[[col.count(n) for n in range(4)] for col in zip(*group)])
    elapsed = perf_counter()-start
    print(elapsed)
    (t.DEST/'errors.json').write_text(json.dumps(dict(metrics=metrics,seconds=elapsed))+'\n')
