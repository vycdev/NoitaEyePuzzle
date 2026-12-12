"""Direct DFS replay of all ending permutations via a compiled helper."""
import json, hashlib, subprocess, time
from itertools import product, permutations, combinations
from gaps import common
from screen import OUT, load
from replay import read

def subsets(w):
    # Every feasible ending must lie inside one of these greedy-prefix intervals.
    for ps in combinations(range(9),4):
        rows = [w[p] for p in ps]
        for a,end in common([v[:-5] for v in rows],11):
            options = []
            for v,j in zip(rows,end):
                opt = []
                for i in range(len(v)-15):
                    if v[i]!=a[0]:
                        continue
                    k = i
                    try:
                        for x in a[1:]:
                            k = v.index(x,k+1)
                    except ValueError:
                        continue
                    h = min(len(v),i+100)
                    if k+5<h:
                        opt.append((k+1,h,i))
                options.append(opt)
            for intervals in product(*options):
                pool = [set(v[l:h]) for v,(l,h,i) in zip(rows,intervals)]
                names = [[p for p,u in enumerate(pool) if set(a[q] for q in t)<=u]
                         for t in [(4,),(4,6),(2,3,4),()]]
                for o in product(*names):
                    if len(set(o))!=4:
                        continue
                    for b in (0,1):
                        tails = [rows[p][intervals[p][0]:intervals[p][2]+99+b] for p in o]
                        for sep in (sorted(set.intersection(*map(set,tails))-set(a)) if b else [None]):
                            z = [v[v.index(sep)+1:] if b else v for v in tails]
                            if any(len(v)<5 for v in z):
                                continue
                            r = list(a)+([sep] if b else [])
                            yield b,[len(r),*r,a[4],a[6],a[2],a[3],*(x for v in z for x in [len(v),*v])]

def main():
    tic = time.monotonic()
    raw = read()
    chart = sorted({66}|{x for v in raw for x in v})
    w = [tuple(chart.index(x) for x in v) for v in raw]
    assert w==load()[1]
    units = list(subsets(w))
    print(len(units),time.monotonic()-tic,flush=True)
    byarm = []
    for b in (0,1):
        packed = '\n'.join(' '.join(map(str,row)) for flag,row in units if flag==b)
        raw = subprocess.check_output(['generated/work_W562/confirm'],input=packed.encode())
        n = 1440000
        assert len(raw)==sum(flag==b for flag,row in units)*n
        union = 0
        for j in range(0,len(raw),n):
            union |= int.from_bytes(raw[j:j+n],'big')
        byarm.append(union)
    bits = (byarm[0]|byarm[1]).to_bytes(n,'big')
    digest = hashlib.sha256(bits).hexdigest()
    stats = json.loads((OUT/'orbit.json').read_text())
    assert digest==stats['hash']
    last = list(permutations(range(5),2))
    mid = list(permutations(range(5)))
    ix = [mid.index((a,b,c,e,d))*20+last.index((y,x)) for a,b,c,d,e in mid for x,y in last]
    assert all(bits[j+k]==bits[j+r] for j in range(0,n,2400) for k,r in enumerate(ix))
    data = dict(frames=len(units),counts=[x.to_bytes(n,'big').count(1) for x in byarm],
                digest=digest,seconds=time.monotonic()-tic)
    print(data)
    (OUT/'confirm.json').write_text(json.dumps(data)+'\n')

if __name__=='__main__':
    main()
