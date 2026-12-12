"""Common forcing, simultaneous C and P taps at the two title delays."""
from time import perf_counter
import json
import subprocess
import sys
from sweep import BANKS, ns, books, t


def inputs():
    for bank in BANKS:
        yield [len(bank),*bank]
    yield ns
    yield from t.base558.packet()[2]
    for i in range(96):
        rd = t.rng('Mixture',i)
        a,b,d,e,s = [rd.randrange(1,83) for _ in range(5)]
        if i<16:
            if i&1:
                a = 0
            else:
                d = 0
            if i&2:
                e = 0
            else:
                b = 0
        if 16<=i<24:
            a,b = -d%83,-e%83
        yield [a,b,d,e,s]
        text = books[i%2]
        off = rd.randrange(len(text)-1400)
        p = [[z*pow(s,-1,83)%83 for z in text[off+140*j:off+140*j+n]]
             for j,n in enumerate(ns)]
        x = [[] for n in ns]
        for k in range(135):
            values = []
            for j,n in enumerate(ns):
                if k<n:
                    w = p[j][k]
                    if k>=4:
                        w += a*x[j][k-4]+d*p[j][k-4]
                    if k>=33:
                        w += b*x[j][k-33]+e*p[j][k-33]
                    values.append((j,w))
            blocked = {((x[j][-1] if k else 66)-z)%83 for j,z in values}
            f = rd.choice(sorted(set(range(83))-blocked))
            for j,w in values:
                x[j].append((w+f)%83)
        assert all(map(t.base558.legal,x))
        yield from x


def main(name):
    start = perf_counter()
    assert name in ['mix','mixedcheck']
    data = '\n'.join(' '.join(map(str,row)) for row in inputs())+'\n'
    results = []
    progress = 0
    with subprocess.Popen(['generated/work_W564/'+name],stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE,text=True) as proc:
        proc.stdin.write(data)
        proc.stdin.close()
        for line in proc.stdout:
            if line.startswith('done'):
                progress += 1
                assert int(line.split()[1])==progress
                if progress==1 or progress%10==0:
                    print(name,progress,round(perf_counter()-start,2),flush=True)
            else:
                results = list(map(int,line.split()))
        assert proc.wait()==0
    assert progress==83 and len(results)==12 and results[6:]==[0]*6
    elapsed = perf_counter()-start
    print(results,elapsed)
    (t.DEST/(name+'.json')).write_text(json.dumps(dict(metrics=results,seconds=elapsed))+'\n')


if __name__=='__main__':
    main(sys.argv[1])
