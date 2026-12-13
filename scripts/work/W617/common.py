from collections import Counter
import itertools
import time
from marker import A, MENU, TMP, books, data, fifo, save
import subprocess


def test(rows,slopes,width):
    seq = list(itertools.chain(*zip(*rows)))
    req = [' '.join(map(str,[len(seq)//9,a,width,*seq])) for a in slopes]
    result = subprocess.check_output([str(TMP/'common')],input='\n'.join(req)+'\n',text=True)
    parsed = [list(map(int,r.split())) for r in result.splitlines()]
    assert len(parsed)==len(slopes)
    return parsed


def tiny():
    # Exhaust every clock with two panels, 4 cells, mod 5 and source interval size 2.
    for y in itertools.product(range(5),repeat=4):
        histories = {()}
        parents = {0}
        for t,z in enumerate(y):
            histories = {h+(v,) for h in histories for k in (0,*y[:t],*h)
                         for v in [(z-k)%5] if v in (0,1,4)}
            candidates = {(z-k)%5 for k in parents}&{0,1,4}
            assert {h[-1] for h in histories}<=candidates
            parents.update(candidates|{z})


def main():
    start = time.perf_counter()
    tiny()
    controls = []
    for lang,texts in books():
        x = [list(map(A.index,s[:97])) for s in texts[:9]]
        for m in MENU[:48]:
            w = [fifo(m,b,True) for b in x]
            z = test(w,[1],30)[0][2:]
            assert 0 not in z
            controls.append([lang,m[1],m[2],len(z)-1 if -1 in z else None])
            for t in range(97):
                u = t-8+int(m[2][t%4])
                parent = x if m[1]=='x' else w
                h = [0]*9 if u<0 else [p[u]-parent[0][u] for p in parent]
                assert all((w[j][t]-w[0][t]-h[j])%83==(x[j][t]-x[0][t])%83
                           and 0<=x[j][t]<30 for j in range(9))
    save('common_K.json',controls)
    print(Counter(r[3] for r in controls),time.perf_counter()-start,flush=True)
    w = data()[2]
    for width in range(30,84):
        rows = test(w,range(1,83),width)
        save('common%d.json'%width,rows)
        print(width,Counter(len(r)-3 if r[-1]==0 else -1 for r in rows),
              max(max(r[2:]) for r in rows),time.perf_counter()-start,flush=True)
        if any(r[-1]!=0 for r in rows):
            break


if __name__=='__main__':
    main()
