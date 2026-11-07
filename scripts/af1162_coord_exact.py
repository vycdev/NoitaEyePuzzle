"""Exact affine-coordinate algebra front end, then original CP encoding.

No target is loaded on import. Algebraic rejections exhaust all82 reference
multipliers, and every branch trace is independently replayed. Stalled branches
fall through to the unchanged1161CP solver; they never count as rejections.
"""
from af1162_common import *
from collections import Counter
from af1162_coord import verify,solve as cp_solve
defs(ROOT/'scripts/affine_algebra_probe.py',{'coefficients','propagate','verify_trace','finite_enumeration'},globals())

def solve(spec):
    start=time.monotonic()
    if 'maps' in spec: maps=spec['maps'];hits=None
    else:
        from af1162_nulls import independent_detect
        hits=independent_detect(spec['ciphertext']);maps=[h['arrows'] for h in hits]
    md=[dict(edges) for edges in maps]
    assert all(len(d)==len(edges) and len(set(d.values()))==len(d) for d,edges in zip(md,maps))
    refs=[i for i,d in enumerate(md) if any(u!=v for u,v in d.items())]
    audit=None;trials=[]
    ordered=sorted(refs,key=lambda i:(-len(md[i]),i))
    if not spec.get('all_references'):ordered=ordered[:1]
    for ref in ordered:
        if time.monotonic()-start>=spec.get('seconds',600):break
        audit=finite_enumeration(md,83,reference=ref)
        summary={k:v for k,v in audit.items() if k!='branches'}
        trials.append(summary)
        if audit['conditional_exclusion']:
            return dict(status='UNSAT',complete=True,encoding='EXACT82_ALLREFS' if spec.get('all_references') else 'EXACT82',algebra=summary,reference_trials=trials,proof=audit,detected_passages=len(hits) if hits is not None else None,seconds=time.monotonic()-start)
        for b in audit['branches']:
            if b['status']=='recovered':
                coords=[b['coordinates'][str(i)] for i in range(83)]
                acts=[b['affine_coefficients'][str(i)] for i in range(len(maps))]
                assert verify(maps,coords,acts)
                return dict(status='SAT',complete=True,encoding='EXACT82_ALLREFS' if spec.get('all_references') else 'EXACT82',algebra=summary,reference_trials=trials,coordinates=coords,actions=acts,exact_replay=True,plaintext=None,detected_passages=len(hits) if hits is not None else None,seconds=time.monotonic()-start)
    other=dict(spec,maps=maps,seconds=max(.01,spec.get('seconds',600)-(time.monotonic()-start)))
    o=cp_solve(other);o.update(encoding='EXACT82_ALLREFS_THEN_CP' if spec.get('all_references') else 'EXACT82_THEN_CP',algebra={k:v for k,v in audit.items() if k!='branches'} if audit else None,reference_trials=trials,detected_passages=len(hits) if hits is not None else None,seconds=time.monotonic()-start)
    return o

if __name__=='__main__':write(sys.argv[2],solve(read(sys.argv[1])))
