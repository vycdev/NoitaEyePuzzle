"""Combine the W726 omissions with arbitrary tail-preserving heads."""
import time
import random
from collections import Counter
import numpy as np
from inputs726 import eye, atlas, GROUPS, DROP, dump
from universal import comparisons, other_rows, equations, exact, dense, tokens, backwards
from deletion import check as sd_constant
from lattice import euclid,lll
from kernel import matrices
from lift import dual
from order import cycle_rows,separate,recheck,bounds,verify
from dual import terms
import verify_cover


def choices(m,rows,freq,rng):
    # Numerical rank here orders proposals only. No credit without the
    # actual checked integer identity.
    scoring = sorted(rows,key=lambda e:(-freq[e],e))
    scoring = [e for e in scoring if any(terms(m,e).values())]
    for i in range(3):
        q = scoring.copy()
        if i:
            rng.shuffle(q)
        a,b,c = matrices(m,q)
        def width(n):
            return n-int(np.linalg.matrix_rank(a[:n]))
        if width(len(q))<=28:
            yield q
            break
        lo,hi = 1,len(q)
        while hi-lo>1:
            j = (lo+hi)//2
            if width(j)<=28:
                lo = j
            else:
                hi = j
        yield q[:lo]


def propose(m,pairs,rows,d,deadline):
    a,b,c = matrices(m,rows)
    k = euclid(a,deadline)
    if not len(k):
        return
    k = lll(np.hstack((k,4*(k@b))),deadline)[:,:len(a)]
    assert not np.any(k@a)
    alt = recheck(m,pairs,d,rows,k)
    values = []
    sel = []
    for i,(fixed,order) in enumerate(alt):
        x,y = bounds(fixed,order)
        if y//82==(x-1)//82+1:
            sel.append(i)
            values.append(y//82*82)
    if not sel:
        return
    k = k[sel]
    bits = k@b
    target = np.array(values)-(k@c).ravel()
    weight = dual(bits,target)
    cycles = []
    if weight is None:
        edges = sorted({key[1:] for row in rows for key in terms(m,row) if key[0]=='b'})
        inequalities = cycle_rows(edges)
        if not inequalities:
            return
        ans = separate(bits,target,inequalities)
        if ans is None:
            return
        weight,cycles = ans
    verify([alt[i] for i in sel],values,weight,cycles)
    active = np.flatnonzero(weight)
    basis = k[active]
    idx = np.flatnonzero(np.any(basis,axis=0))
    return dict(total=1,d=d,rows=[rows[j] for j in idx],basis=basis[:,idx].tolist(),
                proofs=[dict(weights=weight[active].tolist(),cycles=cycles)])


def run():
    t0 = time.monotonic()
    rng = random.Random(726)
    m = eye()
    board,tail,raw,_ = verify_cover.inputs()
    assert all(m[i][c]==x for (i,c),x in board.items())
    ids,alt = tokens(m),backwards(m)
    at = atlas()
    jobs = {drop:sorted(set(e for i in GROUPS['HR'] if i not in drop for e in at[i])) for drop in DROP}
    answers = {drop:{'drop':drop} for drop in jobs}
    proofs = []
    counts = Counter()

    def machine(rows,pairs,d,mode,u):
        status = exact(list(equations(rows,ids,mode,u,True)))
        assert status==dense(pairs,d,alt,mode,u,True)
        return status!='-'

    for d in (4,3,2,1):
        need = [drop for drop in jobs if not {'SD','U0','U1'}<=answers[drop].keys()]
        if not need or time.monotonic()>t0+1200:
            break
        dirs = {x:tuple(sorted(other_rows(jobs[x],d))) for x in need}
        cache = {}
        freq = Counter(e for tt in dirs.values() for e in tt)
        for drop in sorted(need,key=lambda x:(len(dirs[x]),x)):
            if time.monotonic()>t0+1200:
                break
            ans = answers[drop]
            pairs = jobs[drop]
            rows = dirs[drop]
            if rows in cache:
                counts['aliased'] += 1
                for field,v in cache[rows].items():
                    if field not in ans:
                        ans[field] = v
            else:
                counts['distinct'] += 1
                for u in (0,1):
                    field = 'U'+str(u)
                    if field not in ans and machine(rows,pairs,d,'T',u):
                        ans[field] = d
                if 'SD' not in ans:
                    possible = set(comparisons(pairs,d))
                    match = next((i for i,rec in enumerate(proofs) if rec['d']>=d and
                                  all((a,b) in possible or (b,a) in possible for a,b in rec['rows'])),None)
                    if match is None:
                        deadline = min(t0+1200,time.monotonic()+90)
                        for sample in choices(m,rows,freq,rng):
                            counts['SDattempts'] += 1
                            try:
                                cert = propose(m,pairs,sample,d,deadline)
                            except TimeoutError:
                                counts['timeout'] += 1
                                break
                            if cert:
                                match = len(proofs)
                                proofs.append(cert)
                                break
                    if match is not None:
                        ans['SD'] = d
                        ans['proof'] = match
                cache[rows] = {k:v for k,v in ans.items() if k!='drop' and (v==d or k=='proof')}
                print(d,drop,ans,len(proofs),round(time.monotonic()-t0,2),flush=True)
            if 'proof' in ans:
                proof = dict(proofs[ans['proof']],d=ans['SD'])
                verify_cover.check(proof,board,tail,pairs)
        # Revalidate decisions at the current depth, including cached rows.
        for drop in need:
            ans = answers[drop]
            for u in (0,1):
                if ans.get('U'+str(u))==d:
                    assert machine(dirs[drop],jobs[drop],d,'T',u)
        print(d,counts,flush=True)
    for drop,pairs in jobs.items():
        ans = answers[drop]
        if ans.get('SD',0)<4:
            why = sd_constant(m,pairs,4,'C',True)[0]
            if why!='-':
                ans['SD_C'] = 4
        for u in (0,1):
            if ans.get('U'+str(u),0)<4 and machine(list(other_rows(pairs,4)),pairs,4,'C',u):
                ans['U'+str(u)+'_C'] = 4
    for i,p in enumerate(proofs):
        dump(f'omission-{i}.json',p)
    dump('omissions.json',dict(answers=list(answers.values()),counts=counts,nproofs=len(proofs),
                               seconds=round(time.monotonic()-t0,3)))


if __name__=='__main__':
    run()
