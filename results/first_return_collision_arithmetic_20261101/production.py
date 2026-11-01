"""Frozen production, fixtures, pilot recipes and final report renderer."""
import copy
import hashlib
from collections import Counter
from itertools import combinations
import arithmetic
import observer
import consumer

def summarize(cell):
    p,n=cell['p'],cell['n']
    signature=Counter(); lengths=Counter(); edges=0; witnesses=0
    for b,d,rows in cell['pairs']:
        types=set()
        for x,y,k,l in rows:
            a,z=sorted((k,l))
            tag=('DIRECT_SINGLE' if z==2 else 'DIRECT_LONG') if a==1 else ('SINGLE_LONG' if a==2 else 'BOTH_LONG')
            types.add(tag); witnesses+=1; lengths[str(a)+','+str(z)]+=1
        if rows:
            edges+=1; signature['+'.join(sorted(types))]+=1
    buckets=Counter(Counter((r[3],r[4]) for r in cell['runs']).values())
    seen=set(); orbits=[]
    for b in range(1,p):
        for d in range(b+1,p):
            if (b,d) not in seen:
                orbit=sorted({(b,d),tuple(sorted((p-b,p-d)))})
                seen.update(orbit); orbits.append([list(q) for q in orbit])
    count=(p-1)*(p-2)//2
    return dict(p=p,n=n,map_states=(p-1)*n,pairs=count,pair_states=count*n,
                runs=len(cell['runs']),edges=edges,absent=count-edges,witnesses=witnesses,
                buckets={str(k):v for k,v in sorted(buckets.items(),key=lambda q:str(q[0]))},
                signature_partition=dict(sorted(signature.items())),length_pairs=dict(sorted(lengths.items())),orbits=orbits)

def decision():
    return dict(label='COLLISION_CHARACTERIZATION_COMPLETE',alpha=[42,52],alpha_status='UNKNOWN',
                historical_search_capped=True,eye_access=False,recovery_credit=False)

def render(obj):
    lines=[obj['decision']['label'],
           'scope=prime/consecutive/fixed-S; alpha=42..52; exact='+obj['decision']['alpha_status']+'; cap=retained']
    for s in obj['summaries']:
        lines.append(' '.join(f'{k}={s[k]}' for k in ('p','n','pairs','pair_states','runs','edges','absent','witnesses')))
    lines.append('object_sha256='+hashlib.sha256(consumer.encoded(obj)).hexdigest())
    return ('\n'.join(lines)+'\n').encode()

def route(cells,mutate=None,report_mutate=None):
    obj=dict(schema='collision827-v1',scope='prime/consecutive/fixed-S',cells=cells,
             summaries=[summarize(c) for c in cells],decision=decision(),discrepancies=[])
    if mutate:
        mutate(obj)
    raw=consumer.encoded(obj); report=render(obj)
    if report_mutate:
        report=report_mutate(report)
    result=consumer.consume(raw,report)
    return dict(object=raw,report=report,consumer=consumer.encoded(result),
                decision=consumer.encoded(obj['decision']))

def rejects(name,cells,mutate=None,report_mutate=None):
    try:
        route(cells,mutate,report_mutate)
    except (AssertionError,ValueError,KeyError,IndexError) as error:
        return dict(name=name,rejected=True,error=str(error),exception=type(error).__name__)
    raise AssertionError('FAULT_ACCEPTED: '+name)

def verify_claims(cell):
    # Two explicit false arithmetic assertions, checked from actual changed witnesses.
    long=next((w for row in cell['pairs'] for w in row[2] if max(w[2:])>2),None)
    both=next((([row[0],row[1]]+w) for row in cell['pairs'] for w in row[2] if min(w[2:])>1),None)
    assert long is not None and both is not None
    return [dict(false_claim='every return has at most two raw hops',counterexample=long),
            dict(false_claim='every collision has a direct participant',counterexample=both)]

def legal_names(cell,names):
    # Supplied label names are only conjugation; no new physical catalogue.
    n=cell['n']; assert sorted(names)==list(range(n))
    inverse={name:x for x,name in enumerate(names)}
    renamed=[]
    for mapping in cell['maps']:
        table={names[x]:names[y] for x,y in enumerate(mapping)}
        renamed.append([inverse[table[names[x]]] for x in range(n)])
    assert renamed==cell['maps']
    for b,d,rows in cell['pairs']:
        transported=[[names[x],names[y],k,l] for x,y,k,l in rows]
        assert sorted([[inverse[x],inverse[y],k,l] for x,y,k,l in transported])==rows
    return dict(accepted=True,sensitivity_credit=0)

def controls():
    # Each fixture remains inside the declared prime/size domain. No full native build.
    c=arithmetic.build(11,7); raw=observer.build(11,7)
    assert c==raw
    route([c]); faults=[]
    def changed(name,change):
        mutant=copy.deepcopy(c); change(mutant)
        assert mutant['maps']!=c['maps'] or mutant['pairs']!=c['pairs'] or mutant['hops']!=c['hops']
        faults.append(rejects(name,[mutant]))
    def skip(c):
        b,a,length,x,y=c['runs'][0]
        c['maps'][b-1][x]=(x+b)%c['p']; c['hops'][b-1][x]=1
    changed('skipped hidden hops',skip)
    def reverse(c):
        c['maps'].reverse(); c['hops'].reverse()
        for row in c['runs']:
            row[0]=c['p']-row[0]
        c['runs'].sort()
    changed('reversed modular order without changing step labels',reverse)
    def omit_pair(c):
        index=next(i for i,row in enumerate(c['pairs']) if not row[2]); c['pairs'].pop(index)
    changed('omitted absent pair',omit_pair)
    def omit_state(c):
        c['maps'][0].pop(); c['hops'][0].pop()
    changed('omitted visible state',omit_state)
    def witness(c):
        row=next(row for row in c['pairs'] if row[2]); row[2][0][1]=(row[2][0][1]+1)%c['n']
    changed('fabricated collision destination',witness)
    def illegal(c):c['pairs'][0][0]=0
    changed('illegal step b0',illegal)
    # Real translated and nonconsecutive physical witnesses precede rejection.
    shifted=copy.deepcopy(c)
    shifted['maps']=[[(y+1)%c['p'] for y in row] for row in c['maps']]
    assert shifted['maps']!=c['maps']
    faults.append(rejects('false fixed-S translation symmetry',[shifted]))
    nc=observer.build(7,5,visible={0,1,2,3,5})
    consecutive=arithmetic.build(7,5)
    assert nc['maps']!=consecutive['maps']
    faults.append(rejects('nonconsecutive set called consecutive interval theorem',[nc]))
    faults.append(rejects('cap called exact',[c],lambda o:o['decision'].update(alpha_status='EXACT')))
    faults.append(rejects('suppressed discrepancy',[c],lambda o:o['discrepancies'].append('injected arithmetic disagreement')))
    faults.append(rejects('altered final report',[c],report_mutate=lambda r:r.replace(b'exact=UNKNOWN',b'exact=EXACT')))
    faults.append(rejects('altered classification count',[c],lambda o:o['summaries'][0].update(edges=0)))
    false_claims=verify_claims(c)
    return dict(faults=faults,false_arithmetic_claims=false_claims,
                legal_reversal=legal_names(c,list(reversed(range(c['n'])))),
                legal_isomorphic_names=legal_names(c,[(x+2)%c['n'] for x in range(c['n'])]),
                fixture_count=18,full_native_catalogues=0,
                interface_only=['cap called exact','suppressed discrepancy','altered final report','altered classification count','illegal step b0','omitted absent pair','omitted visible state'],
                fault_scope='algebraic sensitivity, no statistical family power')

def pilot():
    a=arithmetic.build(101,83); b=observer.build(101,83)
    assert a==b, 'PILOT_ARITHMETIC_DISCREPANCY'
    ra=route([a]); rb=route([b])
    assert ra==rb
    claims=verify_claims(a)
    return dict(native_pairs=4950,native_states=83,pair_states=410850,
                physical_builds=2,byte_equal=True,false_claims_rejected=claims,
                output_bytes=sum(len(x) for x in ra.values()))
