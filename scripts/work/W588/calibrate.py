"""Descriptive calibration. Build calibrate.cpp first."""
from crib import *
from relax import layouts,cost
from orders import cuts
import subprocess


def formats(ws):
    return [tuple(space.join(w).replace('EYES',cuts(m)[1]) for w in ws)
            for space in ['',' '] for m in range(8)]


def packet(rows,ws):
    lines = [''.join(chr(g+40) for g in x) for x in rows]
    for a,b in formats(ws):
        alphabet = sorted(set(a+b))
        assert len(alphabet)<=32
        lines.extend(''.join(chr(65+alphabet.index(c)) for c in q) for q in (a,b))
    return '\n'.join(lines)+'\n'


def native(batch):
    raw = subprocess.check_output(['generated/work_W588/calibrate'],input=batch.encode())
    cells = [list(map(int,line.split())) for line in raw.splitlines()]
    assert len(cells)%16==0
    return [cells[k:k+16] for k in range(0,len(cells),16)]


def reference(rows,ws,k):
    a,b = formats(ws)[k]
    vals = []
    for arm,q in zip(layouts(rows,a,b),[a,b,a+b,a+b]):
        z = [cost(x,q) for p,x in arm]
        if len(vals)<4:
            vals.append(z.count(0))
        vals.append(min(z))
    return vals


def stats(cells):
    return [sum(r[0]+r[2] for r in cells),min(r[4] for r in cells),min(r[5] for r in cells)]


def main():
    start = perf_counter()
    rows,_ = data()
    orig, = native(packet(rows,WORDS))
    for got,rec in zip(orig,json.loads((OUT/'relax.json').read_text())['rows']):
        a,b,c,d=rec['arms']
        assert got==[len(a['hits']),a['minimum'],len(b['hits']),b['minimum'],c['minimum'],d['minimum']]
    obs = stats(orig)
    out = dict(observed=obs)
    tails = [1.,1.]
    for arm in ['N1','words']:
        dist = [Counter() for _ in obs]
        checks = 0
        for start_r in range(999,1998,50):
            batch = [(n1(rows,r),WORDS) if arm=='N1' else (rows,words(r))
                     for r in range(start_r,min(start_r+50,1998))]
            found = native(''.join(packet(*v) for v in batch))
            assert len(found)==len(batch)
            if start_r==999:
                for i,k in enumerate([0,7,9,15]):
                    assert found[i][k]==reference(*batch[i],k)
                    checks+=1
            for cells in found:
                for d,z in zip(dist,stats(cells)):
                    d[z]+=1
        probs = []
        for i,d in enumerate(dist):
            assert sum(d.values())==999
            probs.append((1+sum(v for k,v in d.items() if (k>=obs[i] if i==0 else k<=obs[i])))/1000)
        tails.extend(probs)
        out[arm] = dict(hist=dist,tails=probs,checks=checks)
        print(arm,probs,flush=True)
    adj = [0]*8
    floor = 0
    for j,k in enumerate(sorted(range(8),key=tails.__getitem__)):
        floor = max(floor,min(1,tails[k]*(8-j)))
        adj[k]=floor
    out.update(holm=adj,seconds=perf_counter()-start)
    (OUT/'calibrate.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':
    main()
