"""One-way binding error lower bounds, with independent conflict packing."""
from collections import Counter
import itertools, json, time
from replay import load, flag, OUT


def cost(x,y):
    counts = {}
    for c,r in zip(x,y):
        d = counts.setdefault(c,{})
        d[r] = d.get(r,0)+1
    return len(x)-sum(max(d.values()) for d in counts.values())


def layers(groups,row,a,extra):
    # For each token, place copies into the first layer not yet containing
    # their rank. Each layer of size s forces s-1 errors on disjoint cells.
    result = 0
    for indices in groups:
        bins = []
        for i in indices:
            r = row[a+i+(i>=extra)]
            for layer in bins:
                if r not in layer:
                    layer.add(r)
                    result += 1
                    break
            else:
                bins.append({r})
    return result


def group(x):
    return [[i for i,t in enumerate(x) if c==t] for c in set(x) if x.count(c)>1]


def verify():
    cases = 0
    for n in range(1,6):
        for x in itertools.product(range(2),repeat=n):
            g = group(x)
            for y in itertools.product(range(3),repeat=n):
                expected = min(sum(r!=mapping[c] for c,r in zip(x,y))
                               for mapping in itertools.product(range(3),repeat=2))
                assert expected==cost(x,y)==layers(g,y,0,n)
                cases += 1
    for x in ('ABCABCA','ABACADABC'):
        y = [ord(c) for c in x]
        assert cost(x,y)==0
        for i in range(len(x)):
            assert cost(x,y[:i]+[0]+y[i+1:])==int(x.count(x[i])>1)
            assert layers(group(x),y[:i]+[0]+y[i:],0,i)==0
            assert cost(x[:i]+x[i+1:],y[:i]+y[i+1:])==0
    return cases


def scan(rows,x,mode):
    h = Counter()
    best = len(x)+1
    ties = []
    size = len(x)+{'fixed':0,'extra':1,'missing':-1}[mode]
    for i in range({'fixed':1,'extra':size,'missing':len(x)}[mode]):
        text = x[:i]+x[i+1:] if mode=='missing' else x
        g = group(text)
        for name,row in rows.items():
            for a in range(len(row)-size+1):
                y = row[a:a+size]
                if mode=='extra':
                    del y[i]
                assert len(y)==len(text)
                k = cost(text,y)
                assert k==layers(g,row,a,i if mode=='extra' else size)
                h[k]+=1
                if k<best:
                    best,ties = k,[]
                if k==best:
                    ties.append([name,a+1,i if mode!='fixed' else None])
    print(len(x),mode,sum(h.values()),best,len(ties),ties[0])
    return dict(minimum=best,counts=dict(sorted(h.items())),ties=ties)


def main():
    start = time.perf_counter()
    cases = verify()
    rows = load()
    result = {}
    for t in json.loads((OUT/'screen.json').read_text())['targets']:
        label = str(t['file'])+t['form']
        result[label] = {m:scan(rows,t['tokens'],m) for m in ('fixed','extra','missing')}
        for j,s in enumerate(t['lines']):
            key = str(t['file']+j)+t['form']+'Line'
            if key not in result:
                result[key] = scan(rows,flag(s),'fixed')
    result.update(seconds=time.perf_counter()-start,tests=cases)
    print(result['seconds'],cases)
    (OUT/'errors.json').write_text(json.dumps(result)+'\n')


if __name__=='__main__':
    main()
