"""Generate bounded suffix intervals independently from windows ending at each stem's last sign."""
from itertools import product, combinations
import json,time
from screen import OUT,load
from gaps import backwards

def intervals(v,a,limit):
    # Latest stem start for every possible last sign. Drop contained tail intervals.
    last = -1
    rev = v[::-1]
    for end in range(10,len(v)-5):
        if v[end]!=a[-1]:
            continue
        i = len(v)-end
        try:
            for c in a[-2::-1]:
                i = rev.index(c,i)+1
        except ValueError:
            continue
        hi = min(len(v),len(v)-i+limit)
        if hi>end+5 and hi>last:
            yield end+1,hi
            last = hi

def frames(w,limit):
    for ps in combinations(range(9),4):
        rows = [w[p] for p in ps]
        for a in sorted(backwards([v[:-5] for v in rows],11)):
            for bounds in product(*(intervals(v,a,limit) for v in rows)):
                tails = [v[l:h] for v,(l,h) in zip(rows,bounds)]
                # Every text permutation requires the same stem returns, irrespective of ending order.
                groups = [[j for j,v in enumerate(tails) if all(a[k] in v for k in ks)]
                          for ks in [(4,),(4,6),(4,2,3),()]]
                for o in product(*groups):
                    if len(set(o))==4:
                        yield tuple(ps[j] for j in o),a,tuple(bounds[j] for j in o)


def main():
    tic = time.monotonic()
    head,w = load()
    data = {}
    for length in (99,100,98,102,103):
        g = list(frames(w,length))
        data[length] = g
        print(length,len(g),time.monotonic()-tic,flush=True)
    (OUT/'bounds.json').write_text(json.dumps(dict(bounds=data,seconds=time.monotonic()-tic))+'\n')

if __name__=='__main__':
    main()
