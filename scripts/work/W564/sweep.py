"""Generate positive controls per delay and mode, then compare aggregate counts."""
from itertools import combinations
import json
from time import perf_counter
import subprocess
import sys
from columns import BANKS, MODES, t

pairs = list(combinations(range(1,41),2))
ns = [n-1 for n in t.base558.LENS]
books = list(t.base558.verse())


def packets():
    for bank in BANKS:
        yield [len(bank),*bank]
    yield ns
    yield from t.base558.packet()[2]
    for i,(u,v) in enumerate(pairs):
        for h,mode in enumerate(MODES):
            rd = t.rng('Sweep',4*i+h)
            a,b,s = rd.randrange(83),rd.randrange(83),rd.randrange(1,83)
            yield [a,b,s]
            text = books[(i+h)%2]
            origin = rd.randrange(len(text)-1400)
            p = [[z*pow(s,-1,83)%83 for z in text[origin+140*j:origin+140*j+n]]
                 for j,n in enumerate(ns)]
            x = [[] for _ in ns]
            for k in range(135):
                vals = []
                for j,n in enumerate(ns):
                    if k<n:
                        w = p[j][k]
                        for lag,weight,kind in zip((u,v),(a,b),mode):
                            if k>=lag:
                                w += weight*(x if kind=='C' else p)[j][k-lag]
                        vals.append((j,w))
                blocked = {((x[j][-1] if k else 66)-z)%83 for j,z in vals}
                while True:
                    f = rd.randrange(83)
                    if f not in blocked:
                        break
                for j,w in vals:
                    x[j].append((w+f)%83)
            assert all(map(t.base558.legal,x))
            yield from x


def main(name):
    start = perf_counter()
    if name=='prepare':
        with open('generated/work_W564/inputs.txt','w') as f:
            for row in packets():
                print(*row,file=f)
        print('prepared',perf_counter()-start)
        return
    assert name in ['sweep','audit']
    data = []
    with open('generated/work_W564/inputs.txt') as f:
        with subprocess.Popen(['generated/work_W564/'+name],stdin=f,stdout=subprocess.PIPE,text=True) as proc:
            for line in proc.stdout:
                row = list(map(int,line.split()))
                assert len(row)==6
                data.append(row)
                if len(data)%200==0 or len(data)==4:
                    print(len(data),round(perf_counter()-start,3),flush=True)
            assert proc.wait()==0
    assert len(data)==3120
    prior = json.loads((t.DEST/'columns.json').read_text())['metrics']
    for i,m in enumerate(MODES):
        assert data[4*pairs.index(t.D)+i]==sum(prior[m][0],[])
        print(m,list(map(sum,zip(*data[i::4]))))
    if name=='audit':
        with open('generated/work_W564/recheck.json','w') as f:
            json.dump(dict(metrics=data,seconds=perf_counter()-start),f)
        if not (t.DEST/'sweep.json').exists():
            print('compare after sweep finishes')
            return
        ref = json.loads((t.DEST/'sweep.json').read_text())['metrics']
        assert ref == data
        data = 'all 18720 counts agree'
    secs = perf_counter()-start
    print(name,secs)
    (t.DEST/(name+'.json')).write_text(json.dumps(dict(metrics=data,seconds=secs),separators=(',',':'))+'\n')


if __name__=='__main__':
    main(sys.argv[1])
