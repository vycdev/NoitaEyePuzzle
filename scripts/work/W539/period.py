"""Compile period.cpp under generated/work_W539 then run this driver."""
from fold import folded
from screen import OUT, eyes, json, piles, plant, solve, time, verify, MENU
import subprocess


def word(p,v):
    return ''.join('F' if v>>j&1 else 'B' for j in range(p))


def check(x,w,mirror=False):
    ds = piles(x,w)
    if mirror:
        ds = folded(ds,83)
    result = solve(ds)
    verify(ds,result)
    return result['returns'],result['complete']


def run(x,limit,private=False,mirror=False):
    data = [len(x),limit,int(private)]
    for row in x:
        data.extend([len(row),*row])
    proc = subprocess.run(['generated/work_W539/period'+('_folded' if mirror else '')],input=' '.join(map(str,data))+'\n',
                          text=True,capture_output=True,check=True)
    records = []
    for line in proc.stdout.splitlines():
        p,i,r,u,d,v,z = map(int,line.split())
        y = [x[i]] if private else x
        a,b,c = [word(p,k) for k in (u,v,z)]
        assert check(y,a,mirror)[0]==r==check(y,c,mirror)[0]
        assert check(y,b,mirror)[1]==d
        if p<=4:
            scores = [check(y,word(p,j),mirror) for j in range(1<<p)]
            assert (r,d)==tuple(map(min,zip(*scores)))
        records.append([p,i,r,a,d,b,c])
    final = records[-1][0]
    assert [row[:2] for row in records]==[[p,i] for p in range(25 if private==2 else 1,final+1)
                                            for i in range(len(x) if private else 1)]
    if not private:
        assert final==limit
    elif private==2:
        assert final==limit or records[-1][4]<=27
    else:
        for k in (30,27):
            feasible = [next((p for p,i,r,a,d,b,c in records if i==j and d<=k),None)
                        for j in range(len(x))]
            if k==27 and final<limit:
                assert None not in feasible and max(feasible)==final
            print(k,feasible,flush=True)
    return records


if __name__=='__main__':
    start = time.perf_counter()
    import sys
    if '--extend' in sys.argv:
        rows = run([eyes()[4]],30,2)
        print(rows)
        (OUT/'boundary.json').write_text(json.dumps(dict(seconds=time.perf_counter()-start,
                                                        data=rows))+'\n')
        sys.exit(0)
    mirror = '--fold' in sys.argv
    controls = []
    for k,w in [(27,'FBF'),(30,'FFBB')]:
        packet,counts = plant(k,w,0)
        rows = run(packet,4,mirror=mirror)
        assert rows[len(w)-1][4]<=counts[1]<=k
        controls.append(rows)
    packet = eyes()
    private = [] if mirror else run(packet,24,True)
    print(private[-9:],flush=True)
    shared = run(packet,24,mirror=mirror)
    print(shared,flush=True)
    elapsed = time.perf_counter()-start
    (OUT/('period_folded.json' if mirror else 'period.json')).write_text(json.dumps(dict(seconds=elapsed,controls=controls,
                                   private=private,shared=shared))+'\n')
    print(elapsed)
