"""Two independent samplers for nested no-double nulls."""
from functools import lru_cache
from screen import *


def gaps(body):
    return [i for i in range(1,len(body)) if body[i-1]==body[i]]


class Insertion:
    def __init__(self,x):
        self.items = sorted(Counter(x).items(),key=lambda z:(-z[1],z[0]))
        self.sizes = list(itertools.accumulate((c for _,c in self.items),initial=0))
        self.choices = {}
        @lru_cache(None)
        def count(j,bad):
            if j==len(self.items):
                return int(bad==0)
            n = self.sizes[j]
            c = self.items[j][1]
            opts,weights = [],[]
            for runs in range(1,min(c,n+1)+1):
                for repaired in range(max(0,runs-(n+1-bad)),min(bad,runs)+1):
                    left = bad-repaired+c-runs
                    w = math.comb(bad,repaired)*math.comb(n+1-bad,runs-repaired)
                    w *= math.comb(c-1,runs-1)*count(j+1,left)
                    if w:
                        opts.append((runs,repaired,left))
                        weights.append(w)
            self.choices[j,bad]=opts,list(itertools.accumulate(weights))
            return sum(weights)
        self.total = count(0,0)
        assert self.total
        count.cache_clear()

    def insert(self,j,b,bad,gen=None):
        opts,weights = self.choices[j,bad]
        val,c = self.items[j]
        if gen:
            opts = [opts[bisect_index(weights,gen.randrange(weights[-1]))]]
        broken = gaps(b)
        assert len(broken)==bad
        good = [i for i in range(len(b)+1) if i not in broken]
        def sets(a,k):
            return [gen.sample(a,k)] if gen else itertools.combinations(a,k)
        for runs,repaired,left in opts:
            for a in sets(broken,repaired):
                for d in sets(good,runs-repaired):
                    where = sorted(a+d)
                    for cuts in sets(range(1,c),runs-1):
                        z = b.copy()
                        stops = [0]+sorted(cuts)+[c]
                        for i in reversed(range(runs)):
                            z[where[i]:where[i]] = [val]*(stops[i+1]-stops[i])
                        yield z,left

    def draw(self,g):
        z,bad = [],0
        for j in range(len(self.items)):
            z,bad = next(self.insert(j,z,bad,g))
        assert not bad
        return z

    def all(self,j=0,z=None,bad=0):
        if j==len(self.items):
            yield tuple(z)
        else:
            for w,n in self.insert(j,z or [],bad):
                yield from self.all(j+1,w,n)


from bisect import bisect_right as bisect_index


def joins(b,l,r):
    return b[0]!=l and b[-1]!=r


def check():
    rows = []
    for x in ('00112','0001122','00011122','012345','00112233'):
        oracle = {b for b in itertools.permutations(x) if not gaps(b)}
        f = Insertion(x)
        actual = list(f.all())
        assert len(oracle)==f.total==len(actual) and set(actual)==oracle
        for l,r in [('0',None),('1','1'),('0','1')]:
            assert {b for b in oracle if b[0]!=l and b[-1]!=r}=={b for b in actual if joins(b,l,r)}
        rows.append([x,len(oracle)])
    return rows


def series(b,arm,method,i,n):
    lo,hi = {'N1':(1,len(b)),'suffix':(24,len(b)),'fixed':(25,len(b)-1)}[arm]
    x = b[lo:hi]
    l,r = b[lo-1],b[hi] if hi<len(b) else None
    g = rng(f'bridge-{method}-{arm}',i)
    counts = Counter(x)
    f = Insertion(x) if method=='insert' else None
    rows = []
    tries = 0
    while len(rows)<n:
        tries+=1
        if f:
            y = f.draw(g)
        else:
            g.shuffle(x)
            y = x
            if any(u==v for u,v in zip(y,y[1:])):
                continue
        if not joins(y,l,r):
            continue
        assert Counter(y)==counts and not gaps(y)
        seq = b[:lo]+y+b[hi:]
        assert seq[0]==66 and not gaps(seq)
        rows.append(score(seq[24:]))
    return rows,tries


def main():
    start = time.monotonic()
    wire = eyes()
    method = sys.argv[1]
    result = dict(tiny=check(),arms={})
    n = {'reject':9999,'insert':1999}[method]
    obs = list(map(lambda b:score(b[24:]),wire))
    for arm in ['N1','suffix','fixed']:
        panels = {}
        bank = []
        for i,b in enumerate(wire):
            rows,tries = series(b,arm,method,i,n)
            panels[BODY_NAMES[i]]=dict(tries=tries,mean=statistics.mean(s/k for s,k in rows),
                sd=statistics.stdev(s/k for s,k in rows),support=statistics.mean(k for s,k in rows))
            bank.append(rows)
        packets = list(zip(*bank))
        summary = summarize(obs,packets)
        summary.update(sd=statistics.stdev(float(pool(row)) for row in packets),n=n)
        print(method,arm,summary,flush=True)
        result['arms'][arm]=dict(summary=summary,panels=panels)
    result['seconds']=time.monotonic()-start
    (OUT/('bridge_'+method+'.json')).write_text(json.dumps(result,indent=2)+'\n')


def verify():
    arms = [json.loads((OUT/('bridge_'+k+'.json')).read_text())['arms'] for k in ('reject','insert')]
    for arm in arms[0]:
        a,b = [x[arm]['summary'] for x in arms]
        f = (a['rank']+b['rank']-2)/(a['n']+b['n'])
        se = math.sqrt(f*(1-f)*(1/a['n']+1/b['n']))
        ma = math.sqrt(a['sd']**2/a['n']+b['sd']**2/b['n'])
        assert abs(a['mean']-b['mean'])<=6*ma
        assert abs(a['p']-b['p'])<=6*se+.002
        print(arm,abs(a['mean']-b['mean'])/ma,abs(a['p']-b['p'])/se)

if __name__=='__main__':
    if sys.argv[1]=='verify':
        verify()
    else:
        main()
