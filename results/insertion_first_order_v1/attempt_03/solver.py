"""Joint first-order / anonymous-rank-palette DFS for insertion calibration."""
from itertools import permutations

NODE_CAP=200000
N=83; K=41


def repeat_ranks(bodies, n, k, pivot, left, right):
    """Derive repeated-output ranks from supplied sidebits only."""
    deck=list(sorted(left))+[pivot]+list(reversed(sorted(right)))
    # left prefix ordering is arbitrary; right physical order is reverse outer-in.
    seen_ranks=set(); checks=[]
    for body in bodies:
        d=deck[:]; seen={body[0]}
        for c in body[1:]:
            rank=d.index(c)
            if c in seen: seen_ranks.add(rank)
            d.pop(rank); d.insert(k,c); seen.add(c)
        checks.append(seen_ranks.copy())
    # Repeat ranks are order-invariant. Verify once with mirrored arbitrary sides.
    alt=list(reversed(sorted(left)))+[pivot]+sorted(right)
    alt_ranks=set()
    for body in bodies:
        d=alt[:]; seen={body[0]}
        for c in body[1:]:
            rank=d.index(c)
            if c in seen: alt_ranks.add(rank)
            d.pop(rank); d.insert(k,c); seen.add(c)
    if seen_ranks != alt_ranks:
        raise AssertionError('repeated-event ranks changed under within-side order; theorem mismatch')
    return seen_ranks


def first_constraints(bodies, side_lists):
    """Map c -> event U masks, where U are unseen same-side labels incl c."""
    side_of={c:name for name,labs in side_lists.items() for c in labs}
    masks={name:{c:[] for c in labs} for name,labs in side_lists.items()}
    for body in bodies:
        pivot=body[0]; seen={pivot}
        for c in body[1:]:
            side=side_of.get(c)
            if side is not None and c not in seen:
                u=set(side_lists[side])-seen
                masks[side][c].append(sum(1<<x for x in u))
            seen.add(c)
    return masks


def literal_full(postfirst, bodies, k, palette, pivot_rank):
    initial=list(postfirst); initial.remove(postfirst[k]); initial.insert(pivot_rank,postfirst[k])
    traces=[]; used={pivot_rank}
    for body in bodies:
        d=initial[:]; ranks=[]; states=[]
        for c in body:
            rank=d.index(c)
            if rank not in palette: return None
            used.add(rank); ranks.append(rank); d.pop(rank); d.insert(k,c); states.append(list(d))
        traces.append({'ranks_all_t':ranks,'states_all_t':states,'ending_deck':d})
    return {'initial_deck_witness':initial,'traces':traces,'actual_used_rankset':sorted(used)}


def search(case, node_cap=NODE_CAP):
    n=case['n']; k=case['k']; bodies=case['cipher_bodies']; m=case['inventory_m']
    pivot=bodies[0][0]
    if any(b[0]!=pivot for b in bodies): raise ValueError('common reset requires common first pivot')
    labels=case['sidebit_labels']; bits=case['selected_sidebits']
    if len(labels)!=n-1 or len(bits)!=n-1 or set(labels)!=set(range(n))-{pivot}:
        raise ValueError('selected sidebit vector does not match pivot label ordering')
    left=[c for c,b in zip(labels,bits) if b]; right=[c for c,b in zip(labels,bits) if not b]
    if len(left)!=k or len(right)!=n-k-1: raise ValueError('invalid selected-side counts')
    coverage=len({c for b in bodies for c in b})
    R=repeat_ranks(bodies,n,k,pivot,left,right)
    endpoints_added=False
    if coverage==n and 0<k<n-1:
        endpoints_added=True; R.update((0,n-1))
    out={'index':case['index'],'inventory_m':m,'cipher_label_coverage':coverage,
         'repeated_rank_set':sorted(R),'repeated_rank_support':len(R),
         'endpoints_forced':endpoints_added,'nodes':0,'node_cap':node_cap}
    if len(R)>m:
        return {**out,'status':'INVALID_SELECTED_SIDE_FOR_INVENTORY',
                'reason':'derived repeated-rank support exceeds supplied inventory; this is a per-selected-side calibration result, not a global model exclusion'}
    side_lists={'left':left,'right':right}
    constraints=first_constraints(bodies,side_lists)
    names=sorted(side_lists,key=lambda s:(-sum(len(v) for v in constraints[s].values()),s))
    # Every prefix is a set, and each event count depends only on that set.
    # Thus memoized failed (prefix,palette) states are exact and safe.
    nodes=0; cap_hit=False; answer=None; failed=set()
    def phase_go(phase, prefix, remaining, pset, order_left, order_right):
        nonlocal nodes,cap_hit,answer
        if nodes>=node_cap:
            cap_hit=True; return False
        nodes+=1
        if phase==len(names):
            post=order_left+[pivot]+list(reversed(order_right))
            # pivot rank is anonymous: any already-used rank can witness its first move.
            if not pset: return False
            witness=literal_full(post,bodies,k,pset,min(pset))
            if witness is None or len(set(witness['actual_used_rankset']))>m: return False
            answer={'postfirst_deck':post,'palette':sorted(pset),**witness}
            return True
        name=names[phase]; labs=side_lists[name]; full=sum(1<<x for x in labs)
        if remaining==0:
            if phase+1==len(names):
                return phase_go(phase+1,0,0,pset,order_left,order_right)
            next_name=names[phase+1]
            next_full=sum(1<<x for x in side_lists[next_name])
            return phase_go(phase+1,0,next_full,pset,order_left,order_right)
        key=(phase,prefix,remaining,pset)
        if key in failed:return False
        candidates=[]
        for c in labs:
            bit=1<<c
            if not remaining&bit:continue
            ranks=set()
            for u in constraints[name][c]:
                q=(prefix&u).bit_count()
                ranks.add(q if name=='left' else n-1-q)
            added=ranks-pset
            if len(pset)+len(added)>m:continue
            score=(len(added),-len(constraints[name][c]),c)
            candidates.append((score,c,added))
        candidates.sort()
        for _,c,added in candidates:
            ol=order_left+[c] if name=='left' else order_left
            or_=order_right+[c] if name=='right' else order_right
            if phase_go(phase,prefix|(1<<c),remaining^(1<<c),pset|added,ol,or_):return True
            if cap_hit:return False
        failed.add(key)
        return False
    # Start with a fixed side phase order; rank palette is shared and failure
    # backtracks into every order of the first side.
    found=phase_go(0,0,sum(1<<x for x in side_lists[names[0]]),frozenset(R),[],[])
    out['nodes']=nodes
    if found:
        out.update({'status':'MATCH','rank_palette_witness':answer['palette'],
                    'recoverability':'anonymous used-rank palette and compatible complete deck; no symbol-to-rank or language-key recovery',
                    'postfirst_deck':answer['postfirst_deck'],'initial_deck_witness':answer['initial_deck_witness'],
                    'rank_traces':answer['traces'],'literal_used_rankset':answer['actual_used_rankset']})
    else:
        out['status']='UNKNOWN' if cap_hit else 'EXCLUDED'
        if cap_hit:out['reason']='200000-node per-case cap reached'
        else:out['reason']='joint order/palette search exhausted all candidates'
    return out


def tiny_oracle_validation():
    """Brute palette-union comparison on generated tiny synthetic controls."""
    import random
    rng=random.Random(33991); tested=0; positive=0; negative=0
    for n in range(4,8):
      for trial in range(3):
        k=n//2; pivot=rng.randrange(n); labels=[x for x in range(n) if x!=pivot]
        rng.shuffle(labels); left=labels[:k]; right=labels[k:]
        planted_post=left+[pivot]+list(reversed(right))
        # Cipher bodies derive from anonymous selected-rank values; all bodies share pivot.
        m=max(3,min(5,n)); P=set(rng.sample(range(n),m)); first_rank=min(P)
        initial=planted_post[:]; initial.remove(pivot); initial.insert(first_rank,pivot)
        bodies=[]
        for _ in range(2):
          plain=[first_rank]+[rng.choice(sorted(P)) for _ in range(8)]
          d=initial[:]; cb=[]
          for r in plain:
            c=d[r]; cb.append(c); d.pop(r); d.insert(k,c)
          bodies.append(cb)
        sidebits=[int(x in set(left)) for x in sorted(labels)]
        inp={'index':tested,'n':n,'k':k,'inventory_m':m,'sidebit_labels':sorted(labels),
             'selected_sidebits':sidebits,'cipher_bodies':bodies}
        result=search(inp,node_cap=100000)
        # Independent brute oracle enumerates all within-side orders and literal traces.
        pivot_rankset=repeat_ranks(bodies,n,k,pivot,left,right)
        if len({c for b in bodies for c in b})==n and 0<k<n-1:pivot_rankset.update((0,n-1))
        brute=False
        for lo in permutations(left):
          for ro in permutations(right):
            post=list(lo)+[pivot]+list(reversed(ro))
            d0=post[:]; d0.remove(pivot); d0.insert(min(P),pivot)
            used={min(P)}; valid=True
            for body in bodies:
              d=d0[:]
              for c in body:
                r=d.index(c); used.add(r)
                d.pop(r);d.insert(k,c)
              if not valid:break
            if valid and len(pivot_rankset | used)<=m: brute=True;break
          if brute:break
        assert (result['status']=='MATCH')==brute,(n,result['status'],brute,result.get('reason'))
        if brute:positive+=1
        else:negative+=1
        tested+=1
        # Inventory-negative twin: force capacity below the side-derived repeat set.
        if pivot_rankset:
          bad=dict(inp); bad['inventory_m']=len(pivot_rankset)-1
          neg=search(bad,node_cap=100000)
          assert neg['status']=='INVALID_SELECTED_SIDE_FOR_INVENTORY'
          negative+=1; tested+=1
    return {'status':'PASS','cases':tested,'positive':positive,'negative':negative,'N_max':7}
