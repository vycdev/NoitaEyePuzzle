"""Run from repo root with python3 -B scripts/work/W593/run.py."""
import csv
import ctypes
from collections import Counter
import json
from pathlib import Path
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import corpus
from poly import Field, ONE, X
from checks import rng, tiny, certificate, rank_replay, audit_factors, register

OUT = Path('results/work/W593')
F = Field(83)


def read():
    msgs = corpus.load()
    raw = {name:[] for name in corpus.NAMES}
    with open('data/derived/trigrams.csv') as handle:
        for t in csv.DictReader(handle):
            arr = raw[t['message']]
            assert int(t['index']) == len(arr)
            arr.append(t)
    for name in corpus.NAMES:
        m = msgs[name]
        tri = corpus.triangles(m['rows'])
        assert tri == m['trigrams'] and m['values']==[int(t['value']) for t in raw[name]]
        assert len(tri)==len(raw[name])
        for i,(u,t) in enumerate(zip(tri,raw[name])):
            j = int(t['row_pair'])*2
            # Reconstruct directly from pair-local sequence number.
            k = i-sum(map(len,m['rows'][:j]))//3
            col = k//2*3
            coords = ([(j,col),(j,col+1),(j+1,col)] if k%2==0 else
                      [(j+1,col+2),(j+1,col+1),(j,col+2)])
            digits = ''.join(str(m['rows'][r][c]) for r,c in coords)
            assert t['type']==('down' if k%2 else 'up')==u['type']
            assert digits==t['digits_base5'] and int(digits,5)==int(t['value'])==u['value']
            assert u['coordinates']==[list(v) for v in coords]
    labels = sorted({int(t['value']) for ts in raw.values() for t in ts[1:]})
    assert labels==list(range(83))
    bodies = [[labels.index(int(t['value'])) for t in ts[1:]] for ts in raw.values()]
    assert all(t[0]==66 and legal(t) for t in bodies)
    names = [name[0].upper()+name[-1] for name in raw]
    atlas = json.loads(Path('results/eye_passage_context_atlas_20261029/ATLAS.json').read_text())
    fixed = [set(range(24)) for t in bodies]
    assert len(atlas['rows'])==18
    for pair in atlas['rows']:
        for name,(i,j) in zip(pair['bodies'],pair['coordinates']):
            k = names.index(name)
            assert 0<=i<j<=len(bodies[k])
            fixed[k].update(range(i,j))
    return bodies, [[i for i in range(len(t)) if i not in s] for t,s in zip(bodies,fixed)]


def legal(row):
    return all(x!=y for x,y in zip(row,row[1:]))


def draw(data, mask, rand):
    result = []
    for t, ix in zip(data, mask):
        v = [t[j] for j in ix]
        w = t[:]
        while True:
            rand.shuffle(v)
            for i,c in zip(ix,v):
                w[i] = c
            if legal(w):
                break
        assert sorted(w)==sorted(t)
        result.append(w)
    return result


def plant(data, mask, rand):
    # Meet the target with one or two disjoint swaps, exhaustive one-swap
    # table and a bounded search of first swaps if a second is needed.
    s, r = rand.randrange(83),rand.randrange(83)
    tries = 0
    for t, ix in zip(data,mask):
        need = (r-register_value(t[1:],s))%83
        if not need:
            continue
        swaps = [[] for _ in range(83)]
        for a,i in enumerate(ix):
            for j in ix[:a]:
                diff = (t[j]-t[i])*(pow(2,len(t)-1-i,83)-pow(2,len(t)-1-j,83))
                swaps[diff%83].append((i,j))
        found = False
        for d in [None]+list(range(1,83)):
            for pair in ([()] if d is None else swaps[d]):
                for i,j in swaps[(need-(d or 0))%83]:
                    if i in pair or j in pair:
                        continue
                    tries += 1
                    assert tries<=10000
                    if pair:
                        a,b = pair
                        t[a],t[b] = t[b],t[a]
                    t[i],t[j] = t[j],t[i]
                    if legal(t):
                        found = True
                        break
                    t[i],t[j] = t[j],t[i]
                    if pair:
                        t[a],t[b] = t[b],t[a]
                if found: break
            if found: break
        assert found and register_value(t[1:],s)==r
    return dict(s=s,r=r,attempts=tries)


def register_value(t,s):
    for v in t:
        s = (2*s+v)%83
    return s


def arms(data):
    for cut in [0,1]:
        for rev in [False,True]:
            rows = [t[cut:][::-1 if rev else 1] for t in data]
            for free in [False,True]:
                yield ('P' if cut else 'B')+('R' if rev else 'F')+('S' if free else '0'),rows,free


def arm_controls():
    info = {}
    for j,(name,_,free) in enumerate(arms([[66]])):
        R = rng('wire',j)
        for _ in range(10000):
            s = 7 if free else 0
            data = []
            for n in [98,102,117,101,136,123,118,119,113]:
                t = [66]
                while len(t)<n:
                    c = R.randrange(83)
                    if c!=t[-1]: t.append(c)
                data.append(t)
            rows = list(arms(data))[j][1]
            for row in rows:
                k = -2 if name[:2]=='BR' else -1
                row[k] = (row[k]+(13-register_value(row,s))*(42 if k==-2 else 1))%83
            if all(legal(t) and (name[0]=='B' or t[-1 if name[1]=='R' else 0]!=66) for t in rows):
                break
        else: raise AssertionError
        assert all(register_value(t,s)==13 for t in rows)
        intact = F.check(rows,free)
        assert any(q['ok'] and q['f']==(81,1) for q in intact['factors'])
        k = -2 if name[:2]=='BR' else -1
        for delta in [1,2,3]:
            rows[-1][k]=(rows[-1][k]+delta)%83
            if legal(rows[-1]): break
        broken = F.check(rows,free)
        assert not any(q['ok'] and q['f']==(81,1) for q in broken['factors'])
        info[name]=[intact['count'],broken['count']]
    return info



kernel = ctypes.CDLL('generated/work_W593/kernel.dylib')
kernel.screen.argtypes = [ctypes.c_char_p,ctypes.POINTER(ctypes.c_int)]
fallback = 0


def menu(data):
    global fallback
    assert list(map(len,data))==[98,102,117,101,136,123,118,119,113]
    counts = (ctypes.c_int*8)()
    err = kernel.screen(b''.join(map(bytes,data)),counts)
    assert not err,err
    if -1 in counts:
        fallback += 1
        for j,(_,rows,free) in enumerate(arms(data)):
            if counts[j]<0: counts[j] = F.check(rows,free)['count']
    return list(counts)


def direct(data):
    counts = []
    for _,rows,free in arms(data):
        count=0
        for x in range(1,83):
            points=[]
            for row in rows:
                y=0
                for c in row:
                    y=(y*x+c)%83
                points.append((pow(x,len(row),83),y))
            a,b=points[0]
            s=next(((b-d)*pow(c-a,-1,83)%83 for c,d in points if a!=c),0) if free else 0
            count+=len({(u*s+v)%83 for u,v in points})==1
        counts.append(count)
    return counts


def main():
    start = time.perf_counter()
    res = dict(tiny=tiny(),factor_tests=audit_factors(),arm_controls=arm_controls())
    data,M = read()
    N = [list(range(1,len(t))) for t in data]
    res.update(lengths=list(map(len,data)),free=list(map(len,M)))
    print(res,flush=True)
    for mode,mask in [('N',N),('M',M)]:
        vals = [menu(draw(data,mask,rng(mode,i))) for i in range(999)]
        res[mode] = dict(hist=dict(Counter(map(sum,vals))),counts=list(map(sum,zip(*vals))))
        print(mode,res[mode],time.perf_counter()-start,flush=True)
    for tag in ['positive','negative']:
        controls = []
        for i in range(24):
            R = rng(tag,i)
            t = draw(data,M,R)
            z = plant(t,M,R) if tag=='positive' else {}
            score = menu(t)
            if tag=='positive': assert score[5]>=1 and direct(t)==score
            null = [sum(menu(draw(t,M,rng(f'{tag}-{i}',j)))) for j in range(199)]
            z.update(score=score,hist=dict(Counter(null)),
                     p=(1+sum(v>=sum(score) for v in null))/200)
            controls.append(z)
        res[tag]=controls
        print(tag,sum(z['p']<=.05 for z in controls),time.perf_counter()-start,flush=True)
    results = {}
    for name,rows,free in arms(data):
        z = F.check(rows,free,True)
        certificate(rows,free,z)
        z['independent'] = rank_replay(rows,free)
        results[name] = z
        print(name,z['count'],z['independent'],flush=True)
    res['fallback'] = fallback
    assert menu(data)==direct(data)==[z['count'] for z in results.values()]
    res['score'] = sum(z['count'] for z in results.values())
    for key in ['N','M']:
        res[key]['p'] = (1+sum(n for v,n in res[key]['hist'].items() if v>=res['score']))/1000
    res['seconds'] = time.perf_counter()-start
    (OUT/'certificates.json').write_text(json.dumps(results)+'\n')
    (OUT/'primary.json').write_text(json.dumps(res,indent=2)+'\n')
    print(res['seconds'])


if __name__=='__main__':
    main()
