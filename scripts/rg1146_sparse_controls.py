"""Tiny exhaustive check of sparse chained-primer semantics before Eye access."""
import itertools
import random
from rg1146_admin import OUT,dump,clock
from rg1146_model import CHAIN,spec,bank,chart,slot
from rg1146_sparse import sparse


def run():
    clock('Stage2 sparse checker controls')
    d=spec(CHAIN,n=7,a=2,period=2);coords=[(0,0),(0,97),(1,0),(1,49)]
    public=bank(0,7,2);rows=[]
    def values(key,ranks):
        out=[]
        for (b,t),a in zip(coords,ranks):
            z=(public[a]+key[slot(d,b,t)])%7
            if t>=49:z=chart(b,7)[z]
            if b and t>=49:z=(z+out[1])%7
            out.append(z)
        return out
    for case in range(6):
        rng=random.Random(1146009000+case)
        target=values([rng.randrange(7) for _ in range(2)],[rng.randrange(2) for _ in coords]) if case<3 else [rng.randrange(7) for _ in coords]
        count=sum(values(key,ranks)==target for key in itertools.product(range(7),repeat=2) for ranks in itertools.product(range(2),repeat=4))
        atoms=[dict(body=b,clock=t,glyph=g) for (b,t),g in zip(coords,target)]
        result=sparse(d,atoms)
        assert result['status']==('SAT' if count else 'UNSAT'),(case,result,count)
        rows.append(dict(case=case,tuples=784,accepted_tuples=count,status=result['status'],agrees=True))
    faults=[dict(body=b,clock=0,glyph=b) for b in range(3)]
    assert all(not all(any((site+k)%7==c['glyph'] for site in public) for c in faults) for k in range(7))
    assert sparse(d,faults)['status']=='UNSAT'
    # An unobserved preceding-last glyph is deliberately existential. The
    # two-cell packet below must stay SAT without reading the parent's value.
    key=[2,4];ranks=[0,1,0,1];target=values(key,ranks)
    atoms=[dict(body=1,clock=49,glyph=target[-1])]
    witness=sparse(d,atoms);assert witness['status']=='SAT'
    dump(OUT/'SPARSE_CONTROLS1146.json',dict(rows=rows,tuples=4704,disagreements=0,
         proved_reset_fault='UNSAT',omitted_primer_control='SAT',
         semantics='Sparse chain checker existentially generates earlier unobserved last glyph; no packet context held fixed.'))
    print('SPARSE CONTROLS6/6,4704tuples,provedfault,omittedprimerPASS',flush=True)


if __name__=='__main__':run()
