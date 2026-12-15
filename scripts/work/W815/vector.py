"""Pareto-minimal role budgets, comparing latent endpoints and physical paths."""
from ctypes import CDLL, c_int, c_char_p, POINTER
from itertools import product
from data815 import TMP,select
from prepare import HERE
from census import focus_cases
from search import positions,extract,cap
from run import save,Timer

lib=CDLL(str(TMP/'vector.so'))
ptr=POINTER(c_int)
lib.constrained.argtypes=[c_char_p,c_int,c_int,ptr,ptr]
lib.constrained.restype=c_int
GRID=list(product(range(3),repeat=4))


def le(a,b):
    return all(x<=y for x,y in zip(a,b))


def probe(windows,budget,alt):
    for w,rows in windows if alt else reversed(windows):
        cuts=(c_int*4)()
        if lib.constrained(b''.join(rows),len(rows[0]),alt,(c_int*4)(*budget),cuts):
            return w,tuple(cuts)


def frontier(windows):
    undecided=set(GRID)
    feasible={}
    failed=set()
    probes=0
    while undecided:
        down={q:{v for v in undecided if le(v,q)} for q in undecided}
        up={q:{v for v in undecided if le(q,v)} for q in undecided}
        b=max(sorted(undecided),key=lambda q:min(len(down[q]),len(up[q])))
        a=probe(windows,b,1)
        probes+=1
        if a:
            feasible.update({q:a for q in up[b]})
            undecided-=up[b]
        else:
            failed.update(down[b])
            undecided-=down[b]
    assert len(feasible)+len(failed)==81
    minimal=sorted(b for b in feasible if not any(a!=b and le(a,b) for a in feasible))
    maximal=sorted(b for b in failed if not any(a!=b and le(b,a) for a in failed))
    assert all(not probe(windows,b,0) for b in maximal)
    examples=[]
    for b in minimal:
        w,cuts=probe(windows,b,0)
        rows=dict(windows)[w]
        # Independent Python chart solver, switching only the per-role limits.
        h=dict(b=b)
        code=(HERE/'charts.py').read_text()
        code=code.replace('for a,b in zip(changed[::2],changed[1::2]):',
                          'for role,(a,b) in enumerate(zip(changed[::2],changed[1::2])):')
        code=code.replace('if cost<=2:', 'if cost<=budgets[role]:').replace('cost-2','cost-budgets[role]')
        h['budgets']=b
        exec(compile(code,'vector_charts','exec'),h)
        status,state=h['materialize'](rows,cuts)
        assert status==4
        part=h['complete'](state)
        assert part is not None
        cert=h['certificate'](rows,cuts,state,part)
        assert tuple(cert['costs'])==b
        examples.append((b,w,cuts))
    return dict(minimal=minimal,max_failed=maximal,examples=examples,passed=len(feasible),
                min_total=min(map(sum,minimal)),min_twos=min(x.count(2) for x in minimal),probes=probes)


def run():
    t=Timer()
    results={}
    for name,ct,tx,info in focus_cases():
        core=next(iter(select(ct)[0]))
        data={}
        for n in range(39,34,-1):
            pairs=[(w,extract(ct,w,n)) for w in positions(ct,core,n)]
            data[n]=frontier(pairs)
            if n<39:
                assert all(any(le(a,b) for a in data[n]['minimal']) for b in data[n+1]['minimal'])
            print(name,n,data[n]['minimal'],t.end()['cpu'],flush=True)
            results[name]=data
            save('vector',dict(results=results,timing=t.end()))


if __name__=='__main__':
    cap()
    run()
