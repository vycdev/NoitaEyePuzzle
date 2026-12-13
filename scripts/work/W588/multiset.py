"""Build permute.cpp as generated/work_W588/permute before running."""
from formatting import combine, windows
from orders import cuts,count_orders
from crib import *
from itertools import permutations
import subprocess


def solve(ws,packet):
    assert ws==sorted(ws)
    request = ''.join(' '.join([str(len(ws)),*ws,''.join(chr(v+40) for v in x)])+'\n'
                      for p,s,x in packet)
    reply = subprocess.check_output(['generated/work_W588/permute'],input=request.encode())
    lines = reply.splitlines()
    assert len(lines)==len(packet)
    for (p,s,x),line in zip(packet,lines):
        n,*ids = map(int,line.split())
        assert len(set(ids))==n
        for seq in ids:
            order = tuple(ws[(seq>>(4*j))&15] for j in reversed(range(len(ws))))
            assert sorted(order)==ws and len(set(zip(''.join(order),x)))==len(set(x))
            yield p,s,order


def checks():
    for r in range(24):
        rng = seed('tiny',r)
        ws = sorted(rng.choices(['ABA','CA','B','AA','CB','ABC','C'],k=6))
        n = len(''.join(ws))
        variants = set(permutations(ws))
        assert count_orders(ws)==len(variants)
        x = bytes(rng.choices(range(3+r),k=n))
        t = ''.join(ws)
        y = code(tokens([t],False))
        for v in (x,y):
            got = [z for _,_,z in solve(ws,[(0,0,v)])]
            ok = [z for z in variants if all(v[i]!=v[j] or a==b for i,a in enumerate(''.join(z))
                                             for j,b in enumerate(''.join(z)[:i]))]
            assert sorted(got)==sorted(ok)
    for m in range(8):
        eye = cuts(m)[1]
        for words0 in WORDS:
            original = tuple(eye if w=='EYES' else w for w in words0)
            q = ''.join(original)
            y = code(tokens([q],False))
            j = next(j for j in range(2,len(q)-1) if q[0]!=q[j] and y[0] not in (y[j-1],y[j+1]))
            z = y[:j]+y[:1]+y[j+1:]
            assert legal(z)
            got = set(solve(sorted(original),[(0,0,y),(1,0,z)]))
            assert (0,0,original) in got and (1,0,original) not in got
        # Legal no-double shared block, then a cross-only error. Neither
        # side individually rejects the corrupted placement.
        a,b = [''.join(w).replace('EYES',eye) for w in WORDS]
        h,v = len(a)-len(eye),len('YOUSHOULDSEE')
        y = code(tokens([a+b],False))
        left,right = [(0,0,a,h)],[(1,0,b,v)]
        x,z = y[:len(a)],y[len(a):]
        assert all(map(legal,[x,z]))
        assert all(row['linked']==1 for row in combine([x,z],left,right,eye))
        bad = bytes([x[0]])+z[1:]
        assert legal(bad) and len(set(zip(bad,b)))==len(set(bad))
        assert all(row['joint']==0 for row in combine([x,bad],left,right,eye))


def main():
    start = perf_counter()
    checks()
    rows,_ = data()
    results = []
    for m in range(8):
        chunks,eye = cuts(m)
        out = dict(cuts=chunks,arms=[])
        both = []
        for words0 in WORDS:
            ws = sorted(eye if x=='EYES' else x for x in words0)
            n = sum(map(len,ws))
            packet = list(windows(rows,n))
            found = []
            dig = sha256()
            for p,s,order in solve(ws,packet):
                h = sum(map(len,order[:order.index(eye)]))
                dig.update(json.dumps((p,s,order)).encode()+b'\n')
                found.append((p,s,''.join(order),h))
            both.append(found)
            out['arms'].append(dict(windows=len(packet),orders=count_orders(ws),hits=len(found),
                                coords=len(set((p,s) for p,s,t,h in found)),digest=dig.hexdigest()))
        out['joint'] = combine(rows,*both,eye)
        print(m,[a['hits'] for a in out['arms']],out['joint'],flush=True)
        results.append(out)
    (OUT/'multiset.json').write_text(json.dumps(dict(rows=results,seconds=perf_counter()-start),indent=2)+'\n')


if __name__=='__main__':
    main()
