"""Verify repeated-class capacity by a subset DP, including forced ties."""
from bounds import partitions,calculator
from screen import *
from functools import lru_cache


parts=[tuple(b for b in z if len(b)>1) for z in partitions(9,6)]


def check(p):
    gs=blocks[1][p]
    idx={i:k for k,g in enumerate(gs) for i in g}
    cap=calculator(E[p],gs)
    @lru_cache(None)
    def supports(demands):
        return cap(demands)>0

    @lru_cache(None)
    def count(layout):
        num=0
        for z in parts:
            demands=tuple(sorted(tuple(seq[t] for t in b) for b in z for seq in layout))
            if supports(demands):
                num+=1
                literal=tuple(sorted(tuple(sorted(seq[t] for t in b for seq in layout)) for b in z))
                assert not supports(literal)
        return num

    def verify_impossible(i,j):
        for z in parts:
            g=[{s+3+t for t in b} for s in (i,j) for b in z]
            for s in (i,j):
                for a in range(s,s+3):
                    for b in range(a+2,s+12):
                        # Equivalence closure by relabeling all marked pairs
                        labels={k:k for k in range(s,s+12)}
                        for group in g:
                            labels.update({k:min(group) for k in group})
                        labels[a]=labels[b]
                        groups=defaultdict(list)
                        for k,c in sorted(labels.items()):
                            groups[c].append(k)
                        if any(any(y-x==1 for x,y in zip(t,t[1:])) for t in groups.values()):
                            continue
                        q=tuple(sorted(tuple(idx[k] for k in t) for t in groups.values() if len(t)>1))
                        assert not supports(q)

    d=json.loads((OUT/'capacity.json').read_text())
    res=json.loads((OUT/'resolve.json').read_text())
    for h in (3,1):
        lookup={(r[0],r[1]):r[2:5] for r in d[str(h)][PANELS[p]]['rows']}
        n=0
        for (i,j),gap in G[p].items():
            if gap>3:
                continue
            layout=tuple(tuple(idx[s+h+t] for t in range(9)) for s in (i,j))
            m=count(layout)
            assert lookup.get((i,j),[0,0,0])==[m,m,0]
            n+=m
        for i,j,v in res[str(h)][PANELS[p]]:
            if v=='impossible':
                assert h==3
                verify_impossible(i,j)
        print(h,PANELS[p],n,flush=True)


if __name__=='__main__':
    start=time.monotonic()
    for p,g in enumerate(G):
        if g:
            check(p)
    print(time.monotonic()-start)
