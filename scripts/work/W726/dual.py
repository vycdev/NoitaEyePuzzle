"""Find short linear certificates for SD without solving for any key."""
from collections import Counter,defaultdict
import time
from ortools.sat.python import cp_model as cp
from universal import TAIL, FIXED, comparisons, other_rows, premises
from inputs726 import eye, dump, heads


def split(m,e):
    # y - k. A bit b_ij for i<j means i is before j.
    i,c = e
    x,p = m[i][c],m[i][c-1]
    result = Counter({('t',c):-1})
    if x in FIXED:
        result['c'] += FIXED[x]-int(FIXED.get(p,-1)<FIXED[x])
    else:
        result['x',x] += 1
        if p not in FIXED:
            if p<x:
                result['b',p,x] -= 1
            else:
                result['c'] -= 1
                result['b',x,p] += 1
    return result


def terms(m,row):
    a,b = row
    v = split(m,a)
    v.subtract(split(m,b))
    return v


def seek(m,rows):
    model = cp.CpModel()
    co = defaultdict(list)
    variables = []
    for row in rows:
        t = model.new_int_var(-3,3,'w')
        variables.append(t)
        for k,v in terms(m,row).items():
            if v:
                co[k].append(v*t)
    lo = []
    hi = []
    constant = sum(co.pop('c',[]))
    for k,parts in co.items():
        total = sum(parts)
        if k[0]=='b':
            # sign-safe relaxation: h>=max(coefficient,0), h-coef>=0.
            h = model.new_int_var(0,6*len(parts),'upper')
            model.add(h>=total)
            lo.append(h-total)
            hi.append(h)
        else:
            model.add(total==0)
    z = model.new_int_var(-6*len(rows),6*len(rows),'multiple')
    model.add(constant-sum(lo)>=82*z+1)
    model.add(constant+sum(hi)<=82*z+81)
    solver = cp.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.random_seed = 726
    solver.parameters.max_time_in_seconds = 10
    status = solver.solve(model)
    if status in (cp.FEASIBLE,cp.OPTIMAL):
        return 'certificate',[(e,solver.value(t)) for e,t in zip(rows,variables) if solver.value(t)]
    return solver.status_name(status),[]


def verify(m,pairs,d,path,limit=3):
    # Use the graph closure independently of the consecutive comparisons
    # used by the optimizer. Work with both directed predecessor orders.
    ok = {frozenset(e) for e in comparisons(pairs,d)}
    times = Counter()
    free = Counter()
    neg = Counter()
    fixed = 0
    for (a,b),weight in path:
        assert frozenset([tuple(a),tuple(b)]) in ok and 0<abs(weight)<=limit
        for (i,c),u in [(a,weight),(b,-weight)]:
            times[c] += u
            now,prev = m[i][c],m[i][c-1]
            if now in TAIL:
                fixed += u*(73+TAIL.index(now)+(prev in TAIL and TAIL.index(prev)>TAIL.index(now)))
            else:
                free[now] += u
                if prev not in TAIL:
                    neg[prev,now] -= u
    assert not any(times.values()) and not any(free.values())
    low = high = fixed
    for a,b in {tuple(sorted(e)) for e in neg}:
        low += min(neg[a,b],neg[b,a])
        high += max(neg[a,b],neg[b,a])
    assert low<=high and all(v%2 or v%41 for v in range(low,high+1))
    return low,high


def test(m):
    count = 0
    for dd in heads():
        pos = {v:i for i,v in enumerate(dd)}
        for i,row in enumerate(m):
            for c in range(3,len(row)):
                r = 0
                for key,val in split(m,(i,c)).items():
                    if key=='c':
                        r += val
                    elif key[0]=='x':
                        r += val*pos[key[1]]
                    elif key[0]=='b':
                        r += val*int(pos[key[1]]<pos[key[2]])
                assert r == [v for v in dd if v!=row[c-1]].index(row[c])
                count += 1
    return count


def main():
    t0 = time.monotonic()
    m = eye()
    control = test(m)
    out = {}
    seen = {}
    broken = 0
    for name,g,pairs in premises():
        record = {}
        lo,hi = -1,{'A':15,'B':33,'H':33}[g[0]]
        if name=='repair':
            hi = {'A':7,'B':20,'H':20}[g[0]]
        while hi-lo>1:
            d = (lo+hi)//2
            rows = tuple(sorted(other_rows(pairs,d)))
            if rows not in seen:
                seen[rows] = seek(m,rows)
            status,path = seen[rows]
            data = {'status':status,'rows':len(rows)}
            if path:
                data['interval'] = verify(m,pairs,d,path)
                data['path'] = path
                lo = d
                # A nonzero unbalanced comparison cannot be a certificate.
                testpath = next((p for p in path if p[0][0][1]!=p[0][1][1]),None)
                if testpath:
                    try:
                        verify(m,pairs,d,[testpath])
                    except AssertionError:
                        broken += 1
                    else:
                        raise AssertionError('clock imbalance missed')
            else:
                hi = d
            record[str(d)] = data
            print(name,g,d,status,len(path),round(time.monotonic()-t0,2),flush=True)
        out[name+g] = {'queries':record,'bound':lo+1}
    dump('dual.json',{'results':out,'unique':len(seen),'control':control,
                      'mutants':broken,'seconds':round(time.monotonic()-t0,3)})


if __name__=='__main__':
    main()
