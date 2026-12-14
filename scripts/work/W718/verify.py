"""Global rational sweep. Each full word fixes draws across every row boundary."""
import json
from collections import Counter, defaultdict


from base import A, P, S, OUT, Budget, policies, save, replay
from chain import explicit_bounds, recipe, signature, keysets
from geometry import gap, sweep, witness


class Local:
    """Truncate a global sign word at the first return to its end label."""
    def __init__(self,xs,n,p,rules):
        self.base = [(n-1)*y//p for y in xs]
        self.masks = [[0,0],[0,0]]
        self.n,self.rules = n,rules
        self.cache = {}
        for d,j in enumerate(self.base[1:],1):
            for high in (0,1):
                diff = j+high-self.base[0]
                if diff in (0,1):
                    self.masks[diff][high] |= 1<<d

    def get(self,word):
        lo,hi = self.masks[word&1]
        hits = (~word & lo) | (word & hi)
        assert hits
        marker = (hits & -hits)<<1
        code = marker | (word & (marker-1))
        if code not in self.cache:
            seq = [self.base[j]+((code>>j)&1) for j in range(code.bit_length()-1)]
            peak = len(set(seq))
            options = explicit_bounds(seq,self.n,self.rules) if peak >= self.n-2 else {}
            self.cache[code] = (peak,options)
        return self.cache[code]


def layer(x,n,rules,ends,depth,budget,p=P,mult=A,physical=False):
    lengths = {k:gap(x*pow(mult,-k,p)%p,n,p,mult) for k in ends}
    horizon = max(k+v for k,v in lengths.items())
    xs = [x*pow(mult,-i,p)%p for i in range(horizon+1)]
    windows = {k:Local(xs[k:k+d+1],n,p,rules) for k,d in lengths.items()}
    new = set()
    counts = defaultdict(set)
    peak = Counter()
    cells = checks = 0
    samples = {}
    for word in sweep(xs,n,budget,p):
        cells += 1
        stack = [(0,rules,[])]
        while stack:
            offset,available,history = stack.pop()
            v,options = windows[offset].get(word>>offset)
            if len(history)+1 == depth:
                for r in available:
                    peak[r] = max(peak[r],v)
            for d,masks in options.items():
                legal = masks.keys() & available
                if not legal:
                    continue
                new_history = history+[(d,masks)]
                if len(new_history) < depth:
                    stack.append((offset+d,legal,new_history))
                    continue
                new.add(offset+d)
                for r in legal:
                    sig = signature(new_history,r)
                    counts[r].add(sig)
                    if physical:
                        ds = tuple(i for i,h in sig)
                        if (r,ds) not in samples:
                            pt = witness(xs[:sum(ds)],n,word,p)
                            rows = recipe(new_history,n,pt,r)
                            replay(x,rows,p,mult)
                            samples[r,ds] = word
                            checks += 1
    return counts,new,dict(peak=peak,horizon=horizon,cells=cells,checks=checks,
                           endpoints=len(ends),amount=len(new))


def verify(x,n,rules,budget,p=P,mult=A,max_depth=82,physical=False):
    ends = {0}
    history = {}
    report = []
    for k in range(1,max_depth+1):
        group,nxt,row = layer(x,n,rules,ends,k,budget,p,mult,physical)
        if p == P:
            print(n,k,row,budget.report(),flush=True)
        for rule,items in group.items():
            history[rule,k] = items
        report.append(row)
        if not nxt:
            break
        ends.update(nxt)
    return history,report


def run():
    b = Budget()
    result = []
    for n in (82,83):
        data,steps = verify(S,n,policies(n),b,max_depth=2,physical=True)
        result.append(dict(n=n,steps=steps,feasible=keysets({'%s:%d'%k:v for k,v in data.items()})))
    save('sweep',dict(tests=result,resources=b.report()))
    ref = json.loads((OUT/'chain.json').read_text())
    for test,other in zip(ref['tests'],result):
        assert test['n'] == other['n'] and test['feasible'] == other['feasible']
        for k,r in enumerate(other['steps'],1):
            for rule,peak in r['peak'].items():
                assert test['policies'][rule+':'+str(k)]['peak'] == peak
    print('matched',b.report())


if __name__ == '__main__':
    run()
