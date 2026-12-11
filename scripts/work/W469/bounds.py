"""Finite structural checks. Run from repository root."""
from collections import Counter
from itertools import permutations, product
from time import perf_counter
import json
from screen import OUT, load, formats


def rearranged(x,y):
    a,b = [sorted(Counter(t).values(),reverse=True) for t in (x,y)]
    return len(x)-sum(map(min,a,b))


def layers(x,y):
    a,b = [[s.count(v) for v in set(s)] for s in (x,y)]
    return len(x)-sum(min(sum(c>=t for c in a),sum(c>=t for c in b))
                      for t in range(1,max(a)+1))


def greedy(x,y,inject):
    f,b = {},{}
    n = 1
    for a,v in zip(x,y):
        if f.get(a,v)!=v or (inject and b.get(v,a)!=a):
            n += 1
            f,b = {},{}
        f[a],b[v] = v,a
    return n


def dynamic(x,y,inject):
    # At end i, all valid pieces must start after every earlier
    # conflict's left endpoint. Cost[j] covers the first j cells.
    cost = [0]
    left = 0
    for i in range(len(x)):
        for j in range(i):
            same_x,same_y = x[i]==x[j],y[i]==y[j]
            if (same_x and not same_y) or (inject and same_y and not same_x):
                left = max(left,j+1)
        cost.append(1+min(cost[left:]))
    return cost[-1]


def verify():
    for x in product('AB',repeat=4):
        for y in product(range(3),repeat=4):
            best = min(sum(chart[a]!=b for a,b in zip(x,z))
                       for vals in permutations(range(3),len(set(x)))
                       for chart in [dict(zip(sorted(set(x)),vals))]
                       for z in set(permutations(y)))
            assert best==layers(x,y)==rearranged(x,y)
    for p,ss in formats():
        for s in ss:
            x = p+s
            y = list(map(ord,x))
            assert layers(x,y[::-1])==rearranged(x,y[::-1])==0
            z = y[:len(p)]+[v+100 for v in y[len(p):]]
            for inj in (False,True):
                for method in (greedy,dynamic):
                    assert method(x,y,inj)==1 and method(x,z,inj)==2
                    assert method(p,z[:len(p)],inj)==method(s,z[len(p):],inj)==1


def scan(panels,mode,kind,p,s,reverse,registered):
    counts = Counter()
    parts = [Counter(),Counter()]
    margin = Counter()
    x = p+s
    for name,(c,d,_,joins) in panels.items():
        starts = [j-len(p) for j in joins] if registered else range(len(c)-len(x)+1)
        for start in starts:
            end = start+len(x)
            y = c[start:end][::-1] if reverse else c[start:end]
            phys = d[start:end]
            assert len(y)==len(x)
            delta = rearranged(x,y)
            assert delta == layers(x,phys)
            margin[delta]+=1
            counts['windows']+=1
            for inj in (False,True):
                n = greedy(x,y,inj)
                assert n == dynamic(x[::-1] if reverse else x,phys,inj)
                parts[inj][n]+=1
                if p and s:
                    cut = len(p)
                    a = greedy(p,y[:cut],inj)+greedy(s,y[cut:],inj)
                    yr = phys[::-1] if reverse else phys
                    assert a == dynamic(p,yr[:cut],inj)+dynamic(s,yr[cut:],inj)
                    counts['boundary_'+str(int(inj))]+=int(a==2)
    return dict(spaces=mode,kind=kind,reverse=reverse,registered=registered,
                counts=counts,parts=parts,margin=margin)


def main():
    t = perf_counter()
    verify()
    panels = load()
    rows = []
    for mode,(p,ss) in enumerate(formats()):
        for kind,h,s in [('P',p,''),('a','',ss[0]),('b','',ss[1]),('A',p,ss[0]),('B',p,ss[1])]:
            for rev,reg in [(False,True),(False,False),(True,False)]:
                row = scan(panels,mode,kind,h,s,rev,reg)
                rows.append(row)
                print(mode,kind,'reg' if reg else '-' if rev else '+',
                      *row['counts'].values(),[(c[1],min(c)) for c in row['parts']],
                      min(row['margin']),max(row['margin']))
    (OUT/'bounds.json').write_text(json.dumps(rows,indent=2)+'\n')
    print('seconds',perf_counter()-t)


if __name__=='__main__':
    main()
