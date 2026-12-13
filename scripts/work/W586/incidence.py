"""Orchestrate the homophone relaxation and replay the recorded witnesses."""
from collections import Counter
import json
from time import perf_counter
from subprocess import Popen,PIPE
from list_test import ROOT,OUT,data,plant,lines,ORDERS,MODES,NOUNS,shuffle,words,rng,legal
from replay import spell


def where(packet,key):
    m,i,d,j,a = key
    parts = lines(NOUNS,m,ORDERS[i])
    return [(j+k,a+b) for k,s in enumerate(parts if d else [''.join(parts)]) for b in range(len(s))]


def controls(p,i):
    q,_,key = plant(p,i)
    cells = where(q,key)
    m,o,d,j,a = key
    t = ''.join(lines(NOUNS,m,ORDERS[o]))
    used = {q[u][v] for u,v in cells}
    assert len(used)==len(set(t))
    x,y = list(map(bytearray,q)),list(map(bytearray,q))
    for k in sorted(set(range(83))-used):
        u,v = cells[t.index('N')]
        x[u][v]=k
        if legal(x[u]):
            break
    u,v = cells[0]
    for b in '123':
        r,s = cells[t.index(b)]
        y[u][v]=q[r][s]
        if legal(y[u]):
            break
    assert all(map(legal,x+y))
    return q,tuple(map(bytes,x)),tuple(map(bytes,y)),(MODES.index(m),o,d,j,a)


def run(proc,p,w=NOUNS,target=(-1,)*5,expected=-1):
    proc.stdin.write(' '.join(w).encode()+b' '+b' '.join(bytes(v+65 for v in x) for x in p)+b' '+' '.join(map(str,target)).encode()+b'\n')
    proc.stdin.flush()
    ans = []
    for z in range(8):
        cols = iter(proc.stdout.readline().decode().split())
        a = dict(rows=int(next(cols)),pure=int(next(cols)))
        for k in ('strict','loose'):
            low,key,n = int(next(cols)),next(cols),int(next(cols))
            hist = [[int(next(cols)) for _ in range(3)] for _ in range(n)]
            if key!='-':
                m,o,d,j,b = tuple(map(int,key.split(',')))
                assert 2*m+d==z
                parts = spell(w,MODES[m],ORDERS[o])
                t = sum(parts,[])
                x = b''.join(p[j+l][b:b+len(part)] for l,part in enumerate(parts if d else [t]))
                assert len(set(zip(t,x)))==len(set(x))==low+len(set(t))
                if k=='strict':
                    assert len({v for c,v in zip(t,x) if c==('@',0)})<=1
            a[k] = dict(minimum=low,key=key,hist=hist)
        assert not list(cols)
        ans.append(a)
    assert int(proc.stdout.readline())==expected
    assert sum(a['rows'] for a in ans)==67200
    return ans


def main():
    start = perf_counter()
    p,_ = data()
    with Popen([ROOT/'generated/work_W586/incidence'],stdin=PIPE,stdout=PIPE) as proc:
        for i in range(24):
            q,x,y,key = controls(p,i)
            z = 2*key[0]+key[2]
            for packet,goal in ((q,0),(x,1),(y,99)):
                run(proc,packet,target=key,expected=goal)
        obs = run(proc,p)
        primary = json.loads((OUT/'screen.json').read_text())['rows']
        for z,r in enumerate(obs):
            assert r['pure']==sum(a['exclusive'] for a in primary if 2*MODES.index(tuple(a['mode']))+a['split']==z)
        print(obs,flush=True)
        null = {}
        for arm in ['N1','text']:
            vals = []
            for i in range(999):
                q,w = (shuffle(p,rng(arm,i)),NOUNS) if arm=='N1' else (p,words(i))
                a = run(proc,q,w)
                vals.append([min(u[k]['minimum'] for u in a) for k in ('strict','loose')]+
                            [sum(u['pure'] for u in a[d::2]) for d in (0,1)])
            result = {}
            for j,k in enumerate(('strict','loose')):
                s = min(u[k]['minimum'] for u in obs)
                result[k] = dict(minimum=s,hist=Counter(x[j] for x in vals),tail=(1+sum(x[j]<=s for x in vals))/1000)
            for d in (0,1):
                y = sorted(x[2+d] for x in vals)
                result['pure'+str(d)] = [y[b] for b in (0,24,499,974,998)]
            null[arm] = result
            print(arm,result,flush=True)
        proc.stdin.close()
        assert proc.wait()==0
    (OUT/'incidence.json').write_text(json.dumps(dict(observed=obs,null=null,seconds=perf_counter()-start),indent=1)+'\n')

if __name__=='__main__':
    main()
