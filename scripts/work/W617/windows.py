import sys
import itertools
import time
import subprocess
from marker import A, LENGTHS, MENU, TMP, books, data, save
from expand import links


def request(g,w,pos=None):
    n = len(g)
    lines = [f'{n} {w} {int(pos is not None)}']
    for group in g:
        lines.append(''.join(str(int(i in group)) for i in range(n)))
    if pos is not None:
        lines.append(' '.join(map(str,pos)))
    return '\n'.join(lines)+'\n'


def execute_all(jobs):
    x = subprocess.check_output([str(TMP/'windows')]+sys.argv[1:],input=''.join(jobs),text=True)
    records = [list(map(int,r.split())) for r in x.splitlines()]
    assert len(records)==len(jobs)
    return records


def small():
    jobs,possible = [],[]
    for code in range(256):
        n = 7
        g = [{i} for i in range(n)]
        for t,(x,y) in enumerate([(0,2),(0,3),(0,4),(1,4),(2,5),(3,5),(1,6),(4,6)]):
            if code>>t&1:
                g[x].add(y)
                g[y].add(x)
        pos = next((p for p in itertools.permutations(range(n))
                    if all((p[x]-p[y])%n in (0,1,6) for x,G in enumerate(g) for y in G)),None)
        possible.append(pos is not None)
        jobs.append(request(g,2,pos))
    out = execute_all(jobs)
    assert all(r[-1]>0 or not p for r,p in zip(out,possible))
    print(sum(possible),sum(r[-1]==0 for r in out),flush=True)


def controls0():
    for _,texts in books():
        for word,_,d in MENU[:24]:
            packet = []
            for n,s in zip(LENGTHS,texts):
                q = [ord(c)%83 for c in word]
                row = []
                for t,c in enumerate(s[:n-1]):
                    v = q[int(d[t%4])-1]
                    y = (A.index(c)+pow(v,2+t%4,83)+t%4)%83
                    q = q[1:]+[y]
                    row.append(y)
                packet.append(row)
            g = links(packet,d)
            root = max(range(83),key=lambda j:len(g[j]))
            for k in range(1,13):
                for j in range(k):
                    assert len(set.union(*(g[(root+i-j)%83] for i in range(k))))<=k+58
            # Also exercise a complete positive run in a small induced chart:
            # use the original circular-distance criterion on an evenly spaced subset.
            idx = [83*i//13 for i in range(13)]
            h = [{j for j,v in enumerate(idx) if v in g[u]} for u in idx]
            assert execute_all([request(h,5,range(13))])[0][-1]>0


def main():
    start = time.perf_counter()
    small()
    controls0()
    w = data()[2]
    rows = []
    for _,_,d in MENU[:24]:
        r = execute_all([request(links(w,d),30)])[0]
        rows.append([d,*r])
        print(rows[-1],time.perf_counter()-start,flush=True)
    save('windows_strict.json' if len(sys.argv)>1 else 'windows.json',rows)


if __name__=='__main__':
    main()
