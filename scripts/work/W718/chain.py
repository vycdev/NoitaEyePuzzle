"""One fixed pair of parameters. Recurse on inherited, not reset, triangles."""
from collections import Counter, defaultdict


from base import A, P, S, Budget, policies, ranges, replay, save, digest, OUT
from geometry import leaves, TRIANGLE, point, values, rational


def starts(seq,n,rules):
    """For each first-completion boundary return all admissible hold masks.
    Bit n is 'no hold'. Other bits name the skipped label.
    """
    t = seq[0]
    assert t == seq[-1] and t not in seq[1:-1]
    bit = 1<<t
    seen = bit
    left = n-1
    for d,j in enumerate(seq[:-1],1):
        if not (seen>>j)&1:
            left -= 1
            seen |= 1<<j
        if left > 2:
            continue
        masks = {}
        # A skipped label was either seen (but cannot be t) or missing.
        for rule in rules:
            f = int(rule.endswith('force'))
            hold = 0
            if left == f and not rule.startswith('held'):
                hold |= 1<<n
            if '_' in rule:
                if left == f:
                    hold |= seen ^ bit
                if left == f+1:
                    hold |= ((1<<n)-1) ^ seen
            if hold:
                masks[rule] = hold
        if masks:
            yield d,masks


def explicit_bounds(seq,n,rules):
    """Independent W681/held-style calculation, enumerating the skipped label."""
    loc = {}
    for j in range(len(seq)-2,0,-1):
        loc[seq[j]] = j
    assert seq[0] == seq[-1] and seq[0] not in loc
    out = defaultdict(dict)
    for rule in rules:
        held = '_' in rule
        force = rule.endswith('force')
        options = list(range(n)) if held else []
        if not rule.startswith('held'):
            options.append(n)
        for h in options:
            if h == seq[0]:
                continue
            need = n-(h!=n)-force-1
            if len(loc)-(h in loc) < need:
                continue
            ordered = [0]+sorted(v for k,v in loc.items() if k != h)+[len(seq)-1]
            for d in range(ordered[need]+1,ordered[need+1]+1):
                out[d][rule] = out[d].get(rule,0) | (1<<h)
    return dict(out)


def recipe(history,n,pt,rule):
    rows = []
    for d,masks in history:
        mask = masks[rule]
        h = (mask & -mask).bit_length()-1
        rows.append((d,n,pt,int(rule.endswith('force')),None if h==n else h))
    return rows


def signature(history,rule):
    return tuple((d,masks[rule]) for d,masks in history)


def keysets(by_rule):
    result = {}
    for rule,group in by_rule.items():
        ds = set(tuple(d for d,h in item) for item in group)
        result[rule] = dict(histories=len(group),distinct_lengths=len(ds),
                            total_lengths=ranges(sum(item) for item in ds),
                            histories_sha256=digest(group))
    return result


class Solver:
    def __init__(self,x,n,rules,budget,p=P,mult=A,max_depth=82,physical=True):
        self.x,self.n,self.rules,self.budget = x,n,rules,budget
        self.p,self.mult,self.max_depth = p,mult,max_depth
        self.physical = physical
        self.off = defaultdict(Counter)
        self.histories = defaultdict(set)
        self.metrics = defaultdict(Counter)
        self.examples = {}
        self.checks = 0

    def solve(self,poly=TRIANGLE):
        self.extend(self.x,poly,[],self.rules)
        return self.histories

    def extend(self,x,poly,history,rules):
        n = self.n
        for code,region in leaves(x,n,self.budget,poly,self.p,self.mult):
            k = len(history)+1
            seq = values(x,n,code,self.p,self.mult)
            self.metrics[k]['paths'] += 1
            dist = len(set(seq[:-1]))
            self.metrics[k]['peak'] = max(self.metrics[k]['peak'],dist)
            for rule in rules:
                s = self.off[rule,k]
                s['peak'] = max(s['peak'],dist)
                s['paths'] += 1
            pt = None
            for d,valid in starts(seq,n,rules):
                if pt is None:
                    pt = point(region)
                past = history+[(d,valid)]
                for rule in valid:
                    self.off[rule,k]['pieces_with_length'] += 1
                    self.histories[rule,k].add(signature(past,rule))
                    if self.physical:
                        rows = recipe(past,n,pt,rule)
                        pred = replay(self.x,rows,self.p,self.mult)
                        self.checks += 1
                        if (rule,k) not in self.examples:
                            self.examples[rule,k] = dict(predecessor=pred,point=list(map(str,pt)),
                                  lengths=[r[0] for r in rows],skips=[r[-1] for r in rows])
                if k < self.max_depth:
                    prev = x*pow(self.mult,-d,self.p)%self.p
                    self.extend(prev,region,past,valid.keys())

    def report(self):
        def name(key):
            return '%s:%d'%key
        return dict(n=self.n,levels=self.metrics,forward=self.checks,
                    policies={name(k):v for k,v in self.off.items()},
                    feasible=keysets({name(k):v for k,v in self.histories.items()}),
                    examples={name(k):v for k,v in self.examples.items()})


class Found(Exception):
    pass


class OneChain(Solver):
    """Stop at a single verified positive. Any suffix shares the same sampler."""
    def extend(self,x,poly,history,rules):
        n = self.n
        for code,region in leaves(x,n,self.budget,poly,self.p,self.mult):
            k = len(history)+1
            self.metrics[k]['paths'] += 1
            for d,valid in starts(values(x,n,code,self.p,self.mult),n,rules):
                past = history+[(d,valid)]
                if k < self.max_depth:
                    prev = x*pow(self.mult,-d,self.p)%self.p
                    self.extend(prev,region,past,valid.keys())
                else:
                    pt = point(region)
                    assert set(valid) == set(self.rules)
                    rows = recipe(past,n,pt,'held_force')
                    # Replay every suffix, including all target sizes.
                    pred = [replay(self.x,rows[:j]) for j in range(1,len(rows)+1)]
                    self.certificate = dict(n=n,point=list(map(str,pt)),
                             polygon=[list(map(str,v)) for v in rational(region)],
                             backwards=[dict(length=d,hold=h,predecessor=y,mask=hex(m['held_force']))
                                        for (d,_,_,_,h),(_,m),y in zip(rows,past,pred)],
                             paths=sum(m['paths'] for m in self.metrics.values()))
                    raise Found


def run():
    assert (OUT/'relax.json').is_file()
    budget = Budget()
    result = []
    for n in (82,83):
        test = Solver(S,n,policies(n),budget,max_depth=2)
        test.solve()
        result.append(test.report())
        print(n,test.metrics,test.off,test.checks,budget.report(),flush=True)
    deep = OneChain(S,83,('held_force','optional_force'),budget)
    try:
        deep.solve()
    except Found:
        pass
    assert len(deep.certificate['backwards']) == 82
    save('chain',dict(tests=result,witness=deep.certificate,resources=budget.report()))
    print('82 attained',deep.certificate['paths'],budget.report())


if __name__ == '__main__':
    run()
