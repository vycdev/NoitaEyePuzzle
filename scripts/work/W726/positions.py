"""Follow-up 14: cover all one/two-position releases with signed cycles."""
from collections import Counter
from itertools import combinations
from functools import lru_cache
import time
import csv
from inputs726 import w,OUT,eye,atlas,traces,dump
from trim import union,repair
from universal import comparisons
from closure import Trace,Clock
from check726 import Replay,eliminate,Partition
from screen import cycle
from extend import boundary


class Schedule:
    def __init__(self,pairs,n):
        self.pairs = sorted(pairs)
        self.classes = w.classes(self.pairs)
        self.points = sorted({a for e in pairs for a in e})
        self.vertex = {a:i for i,a in enumerate(self.points)}
        self.releases = list(combinations(self.points,n))
        self.n = n
        self.all = (1<<len(self.releases))-1
        self.masks = {a:0 for a in self.points}
        for j,case in enumerate(self.releases):
            for a in case:
                self.masks[a] |= 1<<j
        partition = Partition(self.points)
        for a,b in self.pairs:
            partition.combine(a,b)
        self.name = partition.labels()

    @lru_cache(None)
    def rows(self,d):
        rows = []
        for a,b in comparisons(self.pairs,d):
            needed = 0
            for i,c in [a,b]:
                for j in range(d+1):
                    needed |= 1<<self.vertex[i,c-j]
            rows.append((a,b,needed))
        return rows

    def reduce(self,release):
        pairs = []
        for cl in self.classes:
            left = [a for a in cl if a not in release]
            pairs.extend(zip(left,left[1:]))
        return pairs

    def verify(self,tr,d,mode,path):
        # Re-derive requirements from raw endpoint labels in a separate
        # partition. Explicitly reduce prime rows, without a potential tree.
        a = set()
        eqs = []
        for i,j in path:
            (p,c),(q,u) = tr.coords[i],tr.coords[j]
            for z in range(-d,1):
                assert self.name[p,c+z]==self.name[q,u+z]
                a.update(((p,c+z),(q,u+z)))
            eqs.append((c if mode=='T' else 0,u if mode=='T' else 0,tr.y[i]-tr.y[j]))
        assert any(eliminate(eqs,p) is None for p in (2,41))
        return a

    def scan(self,tr,ref,d,mode,limit):
        remaining = self.all
        forward = []
        special = set()
        rows = [(tr.index[x],tr.index[y],need) for x,y,need in self.rows(d)]
        while remaining:
            if time.monotonic()>=limit:
                raise TimeoutError
            # A contradiction may cover many sets of released positions.
            lowbit = remaining & -remaining
            release = self.releases[lowbit.bit_length()-1]
            mask = sum(1<<self.vertex[e] for e in release)
            clock = Clock(tr.nclock,mode,82)
            log = []
            for i,j,req in rows:
                if req&mask:
                    continue
                log.append((i,j))
                r = clock.add(tr.t[i],tr.t[j],tr.y[i]-tr.y[j])
                if r:
                    witness = cycle(tr,log,mode,r)
                    touched = self.verify(tr,d,mode,witness)
                    assert not touched.intersection(release)
                    hit = 0
                    for a in touched:
                        hit |= self.masks[a]
                    remaining &= hit
                    forward.append(touched)
                    break
            else:
                pairs = self.reduce(release)
                r,i,v,e,t,_ = tr.solve(tr.bind(pairs),d,mode)
                bad,ii,vv,tt = ref.solve(pairs,d,mode)
                assert bool(r)==bool(bad) and (i,v)==(ii,vv) and (r or t==tt)
                if not r:
                    return (False,len(forward),len(special),release,e,t)
                special.add(release)
                remaining ^= lowbit
        # Transpose proof membership: each point has a bit per covering
        # cycle that it would break. Their union must miss at least one.
        broken = {a:0 for a in self.points}
        for i,touched in enumerate(forward):
            for a in touched:
                broken[a] |= 1<<i
        all_cycles = (1<<len(forward))-1
        if self.n==1:
            assert all(v!=all_cycles or (a,) in special for a,v in broken.items())
        else:
            assert all((broken[a]|broken[b])!=all_cycles or (a,b) in special
                       for a,b in combinations(self.points,2))
        return True,len(forward),len(special),(),0,0


def main():
    start = time.monotonic()
    tab = atlas()
    out = []
    calls = Counter()
    for name,pairs in [('H',union(tab)),('repair',union(repair(tab)))]:
        for n in (1,2):
            s = Schedule(pairs,n)
            for tag,z,y in traces(eye()):
                tr = Trace(y,z)
                ref = Replay(y,z)
                for mode in 'CT':
                    limit = time.monotonic()+120
                    @lru_cache(None)
                    def check(d):
                        value = s.scan(tr,ref,d,mode,limit)
                        calls['scans'] += 1
                        calls['cycles'] += value[1]
                        calls['fallback_fail'] += value[2]
                        return value
                    try:
                        first = boundary(43,lambda d:check(d)[0])
                        assert 0<first<=43
                        _,k,v,*rest = check(first-1)
                        _,_,_,example,edges,ties = check(first)
                        out.append((name,n,len(s.releases),tag,mode,first,k,v,edges,ties,
                                    ' '.join(f'{w.SHORT[p]}.{c}' for p,c in example)))
                    except TimeoutError:
                        out.append((name,n,len(s.releases),tag,mode,'UNKNOWN'))
            print(name,n,Counter(r[5] for r in out if r[0]==name and r[1]==n),round(time.monotonic()-start,2),flush=True)
            s.rows.cache_clear()
    with (OUT/'positions.tsv').open('w') as f:
        wr = csv.writer(f,delimiter='\t',lineterminator='\n')
        wr.writerow('layout n choices trace k first cyclesBefore fallbackBefore edges ties example'.split())
        wr.writerows(out)
    dump('positions.json',dict(calls= calls,seconds=round(time.monotonic()-start,3)))


if __name__=='__main__':
    main()
