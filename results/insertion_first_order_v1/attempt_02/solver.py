"""Subset-rank DFS for supplied-side/supplied-palette insertion calibration."""
from itertools import permutations

N=83; K=41; NODE_CAP=200000


def make_constraints(bodies, side_labels):
    """One bitmask U and allowed q set for each first occurrence of c."""
    sset=set(side_labels); cons={c:[] for c in side_labels}
    for body in bodies:
        seen=set([body[0]])
        for c in body[1:]:
            if c in sset and c not in seen:
                u=sset-seen
                cons[c].append(sum(1<<x for x in u))
            seen.add(c)
    return cons


def _pop(x): return x.bit_count()


def solve_side(bodies, side_labels, allowed, side_name, node_cap=NODE_CAP, universe_n=N):
    labels=sorted(side_labels); full=sum(1<<x for x in labels)
    constraints=make_constraints(bodies, labels)
    allowed=frozenset(allowed)
    # constraints store absolute deck-distance values converted to number of
    # already placed same-side labels in the outer-to-inner order.
    if side_name == 'left':
        qsets={c:allowed for c in labels}
    else:
        qsets={c:frozenset(universe_n-1-r for r in allowed) for c in labels}
    # Each U is represented by a bitmask; counts are calculated from the prefix.
    nodes=0; hit_cap=False; solution=None
    def possible(prefix, remaining, c):
        for u in constraints[c]:
            q=_pop(prefix & u)
            maxq=q+_pop(remaining & u & ~(1<<c))
            qs=qsets[c]
            if not any(q <= z <= maxq and z < _pop(u) for z in qs):
                return False
        return True
    def visit(prefix, remaining, order):
        nonlocal nodes,hit_cap,solution
        if nodes >= node_cap:
            hit_cap=True; return False
        nodes+=1
        if not remaining:
            solution=order[:]; return True
        # Sound interval bound for every not-yet-placed label.
        for c in labels:
            if remaining & (1<<c) and not possible(prefix,remaining,c): return False
        candidates=[]
        for c in labels:
            bit=1<<c
            if remaining & bit:
                if all(_pop(prefix & u) in qsets[c] for u in constraints[c]):
                    # Prefer labels with more/tighter first-occurrence constraints.
                    score=(len(constraints[c]),-sum(len(qsets[c]) for _ in constraints[c]),-c)
                    candidates.append((score,c))
        candidates.sort(reverse=True)
        for _,c in candidates:
            if visit(prefix|(1<<c),remaining^(1<<c),order+[c]): return True
            if hit_cap: return False
        return False
    found=visit(0,full,[])
    status='MATCH' if found else 'UNKNOWN' if hit_cap else 'EXCLUDED'
    return {'status':status,'nodes':nodes,'node_cap':node_cap,'order':solution,
            'first_event_constraint_count':sum(map(len,constraints.values())),
            'labels_with_constraints':sum(bool(v) for v in constraints.values())}


def literal_trace(postfirst, bodies, palette):
    results=[]
    for body in bodies:
        d=list(postfirst); ranks=[]; states=[]
        for label in body[1:]:
            rank=d.index(label)
            if rank not in palette:
                return None
            ranks.append(rank); d.pop(rank); d.insert(K,label); states.append(list(d))
        results.append({'ranks_t_ge_1':ranks,'states_t_ge_1':states,'ending_deck':d})
    return results


def solve_case(case, node_cap=NODE_CAP):
    pivot=case['ciphers'][0][0]
    left=[int(x) for x in case['left_labels']]
    right=[int(x) for x in case['right_labels']]
    P=set(case['rank_palette'])
    if len(left)!=K or len(right)!=41 or set(left)&set(right) or pivot in left+right:
        raise ValueError('invalid supplied sides')
    if set(left+right+[pivot]) != set(range(N)):
        raise ValueError('sides and pivot must partition 0..82')
    l=solve_side(case['ciphers'],left,P,'left',node_cap)
    r=solve_side(case['ciphers'],right,P,'right',node_cap)
    if l['status']=='EXCLUDED' or r['status']=='EXCLUDED':
        status='EXCLUDED'
    elif l['status']!='MATCH' or r['status']!='MATCH': status='UNKNOWN'
    else:
        post=l['order']+[pivot]+list(reversed(r['order']))
        trace=literal_trace(post,case['ciphers'],P)
        status='MATCH' if trace is not None else 'UNKNOWN'
        if trace is None: reason='DFS order passed first-event constraints but failed complete repeat-event replay'
        else: reason=None
    out={'index':case['index'],'status':status,'left':l,'right':r,'rank_palette':sorted(P),
         'key_palette_witness':case['rank_palette'],'recoverability':'one compatible post-first order found' if status=='MATCH' else 'not established'}
    if status=='MATCH':
        out.update({'postfirst_deck':post,'rank_traces':trace})
    elif status=='UNKNOWN' and 'reason' in locals(): out['reason']=reason
    return out


def tiny_validate():
    """Compare DFS existence/witness with exhaustive permutation oracle."""
    import random
    rng=random.Random(7721); count=0
    for n in range(3,8):
      for _ in range(4):
        k=rng.randrange(1,n); pivot=rng.randrange(n)
        other=[x for x in range(n) if x!=pivot]; rng.shuffle(other)
        sides=[('left',other[:k]),('right',other[k:])]
        body=[pivot]+[rng.randrange(n) for _ in range(12)]
        P=set(r for r in range(n) if rng.random()<0.55)
        for name,labs in sides:
          cons=make_constraints([body],labs)
          brute=[]
          for order in permutations(labs):
            pos={c:i for i,c in enumerate(order)}; ok=True
            for c,us in cons.items():
              for mask in us:
                U={x for x in labs if mask>>x&1}
                q=sum(pos[x]<pos[c] for x in U if x!=c)
                dist=q if name=='left' else n-1-q
                if dist not in P: ok=False; break
              if not ok: break
            if ok: brute.append(order)
          got=solve_side([body],labs,P,name,node_cap=100000,universe_n=n)
          assert (got['status']=='MATCH') == bool(brute),(n,name,got['status'],len(brute))
          if got['status']=='MATCH': assert tuple(got['order']) in {tuple(x) for x in brute}
          count+=1
    return {'status':'PASS','side_cases':count,'N_max':7}
