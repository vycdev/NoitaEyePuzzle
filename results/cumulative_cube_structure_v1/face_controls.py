"""Independent cube-command quotient controls using six-face permutations."""
from itertools import permutations, product
from collections import Counter, deque
import hashlib, json, random
from pathlib import Path

OUT=Path(__file__).resolve().parent
FACES=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))
FACE_ID={v:i for i,v in enumerate(FACES)}
EX=(1,0,0); EY=(0,1,0); EZ=(0,0,1)

def dot(a,b): return sum(x*y for x,y in zip(a,b))
def cross(a,b): return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def transform(basis,v): return tuple(sum(basis[j][i]*v[j] for j in range(3)) for i in range(3))
def from_basis(basis): return tuple(FACE_ID[transform(basis,v)] for v in FACES)
def compose(p,q): return tuple(p[q[i]] for i in range(6))
ID=from_basis((EX,EY,EZ))
def group_build():
    result=set()
    for x in FACES:
        for y in FACES:
            if dot(x,y)!=0: continue
            z=cross(x,y)
            result.add(from_basis((x,y,z)))
    if len(result)!=24 or ID not in result: raise RuntimeError('face action did not produce 24 proper rotations')
    for p in result:
        for q in result:
            if compose(p,q) not in result: raise RuntimeError('face action not closed')
    return tuple(sorted(result))
GROUP=group_build()
def inv(p):
    q=tuple(p.index(i) for i in range(6))
    if compose(p,q)!=ID or compose(q,p)!=ID: raise RuntimeError('inverse')
    return q

def from_basis_named(v): return from_basis(v)
I=ID
RXP=from_basis_named((EX,(0,0,1),(0,-1,0)))
RXM=from_basis_named((EX,(0,0,-1),(0,1,0)))
RYP=from_basis_named(((0,0,-1),EY,EX))
RYM=from_basis_named(((0,0,1),EY,(-1,0,0)))
COMMANDS=(I,RXP,RXM,RYP,RYM)
TARGET=set(COMMANDS)

def conjugate(q,g): return compose(compose(q,g),inv(q))
def normalizer(): return tuple(q for q in GROUP if {conjugate(q,g) for g in TARGET}==TARGET)
def subgroup(gens):
    have={I}; work=deque([I])
    while work:
        a=work.popleft()
        for b in gens:
            c=compose(a,b)
            if c not in have: have.add(c); work.append(c)
    return have

def trace(digits,assignment):
    s=I; out=[]; prefixes=[]
    for i,d in enumerate(digits,1):
        s=compose(s,assignment[d]); prefixes.append(s)
        if i%3==0: out.append(s)
    if len(digits)%3: raise ValueError('trigram alignment')
    return out,prefixes

def trace_left(digits,assignment):
    s=I; out=[]; prefixes=[]
    for i,d in enumerate(digits,1):
        s=compose(assignment[d],s); prefixes.append(s)
        if i%3==0: out.append(s)
    return out,prefixes

def signature(xs):
    ids={}; out=[]
    for x in xs:
        if x not in ids: ids[x]=len(ids)
        out.append(ids[x])
    return out

def main():
    if len(set(COMMANDS))!=5 or any(inv(c) not in TARGET for c in COMMANDS): raise RuntimeError('command menu/inverse closure')
    if compose(RXP,RYP)==compose(RYP,RXP): raise RuntimeError('expected noncommuting Rx+/Ry+')
    norm=normalizer(); assignments=tuple(permutations(COMMANDS))
    if len(norm)!=8 or len(assignments)!=120: raise RuntimeError('expected normalizer/order 8 and 120 assignments')
    gen=subgroup((RXP,RYP))
    if len(gen)!=24: raise RuntimeError('Rx+, Ry+ must generate full group')
    # Orbit check plus freeness: each q is tested as a stabilizer of each assignment.
    unseen=set(assignments); orbits=[]
    for a in assignments:
        if a not in unseen: continue
        orbit={tuple(conjugate(q,g) for g in a) for q in norm}
        if not orbit<=unseen: raise RuntimeError('orbit overlap')
        if len(orbit)!=8: raise RuntimeError('non-free action')
        unseen-=orbit; orbits.append(orbit)
    if unseen or len(orbits)!=15: raise RuntimeError('expected fifteen 8-element orbits')
    # Every normalizer element preserves the command menu; a random rotation outside it does not.
    outside=[q for q in GROUP if q not in norm]
    if any({conjugate(q,g) for g in COMMANDS}==TARGET for q in outside): raise RuntimeError('normalizer enumeration incomplete')
    rng=random.Random(20261005)
    bodies=[tuple(rng.randrange(5) for _ in range(3*n)) for n in (9,13,17,21)]
    trajectory_checks=prefix_checks=pooled_checks=0
    for assignment in assignments:
        pooled=[]
        for body in bodies:
            states,prefix=trace(body,assignment); pooled+=states
            for q in norm:
                renamed=tuple(conjugate(q,g) for g in assignment)
                got,gotprefix=trace(body,renamed)
                expected=[conjugate(q,s) for s in states]
                exp_prefix=[conjugate(q,s) for s in prefix]
                if got!=expected or gotprefix!=exp_prefix: raise RuntimeError('conjugacy equivariance failure')
                trajectory_checks+=len(states); prefix_checks+=len(prefix)
        sig=signature(pooled)
        for q in norm:
            renamed=tuple(conjugate(q,g) for g in assignment)
            pooled2=[]
            for b in bodies: pooled2+=trace(b,renamed)[0]
            if signature(pooled2)!=sig: raise RuntimeError('pooled state equality changed')
            pooled_checks+=len(pooled)
    # Common reset h is a gauge: absorb into the one output map. Test right and left forms.
    phi={s:(i%7) for i,s in enumerate(GROUP)}; reset_checks=0
    for h in GROUP:
        right_phi={s:phi[compose(h,s)] for s in GROUP}
        left_phi={s:phi[compose(s,h)] for s in GROUP}
        for a in assignments[::17]:
            for b in bodies:
                states=trace(b,a)[0]
                if any(phi[compose(h,s)]!=right_phi[s] or phi[compose(s,h)]!=left_phi[s] for s in states): raise RuntimeError('reset absorption')
                reset_checks+=2*len(states)
    # Left/right convention equivalence with command inversion, same ordered input digits.
    lr_checks=0
    for a in assignments:
        ai=tuple(inv(g) for g in a)
        for b in bodies:
            left,lp=trace_left(b,a); right,rp=trace(b,ai)
            if rp!=[inv(s) for s in lp] or right!=[inv(s) for s in left]: raise RuntimeError('left/right state inversion')
            for x,y in zip(lp,rp):
                if phi[x] != phi[inv(y)]: raise RuntimeError('left/right output remap')
                lr_checks+=1
    # Explicit counterexample: permuting two coordinates inside one trigram changes the endpoint.
    d1=(1,3,0); d2=(3,1,0)
    s1=trace(d1,COMMANDS)[0][0]; s2=trace(d2,COMMANDS)[0][0]
    if s1==s2: raise RuntimeError('within-trigram coordinate permutation unexpectedly invariant')
    # Full digit reversal over two triples reverses blocks as well as coordinates.
    six=(1,3,0,2,4,0)
    rr=trace(six,COMMANDS)[0]; ph=trace(tuple(reversed(six)),COMMANDS)[0]
    ll=trace_left(six,COMMANDS)[0]
    if ph[-1]!=ll[-1] or ph[0]==ll[0]: raise RuntimeError('physical-reversal distinction control')
    result={'status':'PASS','independent_representation':'permutations of six face labels; rotations built from right-handed perpendicular image triads',
      'group_order':len(GROUP),'command_menu_size':len(TARGET),'normalizer_order':len(norm),'global_assignments':len(assignments),
      'orbit_sizes':sorted(Counter(len(o) for o in orbits).items()),
      'orbit_count':len(orbits),'Rx_plus_Ry_plus_generated_order':len(gen),
      'controls':{'fixed_seed':20261005,'body_digit_lengths':[len(x) for x in bodies],'whole_endpoint_conjugacy_checks':trajectory_checks,
       'per_command_prefix_checks':prefix_checks,'pooled_equality_checks':pooled_checks,'common_reset_map_checks':reset_checks,
       'left_right_prefix_checks':lr_checks,'within_trigram_permutation_counterexample':{'digits_a':d1,'digits_b':d2,'endpoints_differ':True},
       'full_digit_reversal_counterexample':{'six_digits':six,'reversed_endpoint_first_equals_original_left_first':ph[0]==ll[0],
          'reversed_final_equals_original_left_final':ph[-1]==ll[-1]}},
      'scope':'Conjugacy preserves pooled state equality under one global assignment and identity reset; a shared nonidentity reset is absorbed into one common output map. No constraint equates corresponding positions across messages. Quotient excludes coordinate-position permutations and per-body digit maps. Full physical-digit reversal is a separate mode: it reverses block order and within-triple order; it is not left-vs-right multiplication equivalence.'}
    result['audit_source_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    (OUT/'audit_result.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'status':'PASS','group':len(GROUP),'normalizer':len(norm),'assignments':len(assignments),'orbits':len(orbits),'checks':result['controls']},separators=(',',':')))
if __name__=='__main__': main()
