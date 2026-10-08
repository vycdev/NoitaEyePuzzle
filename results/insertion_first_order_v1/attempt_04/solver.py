"""Factorized known-palette first-order search with bounded palette menus."""
from itertools import combinations, permutations
N=83; K=41; PER_PALETTE_CAP=10000; SIDE_TOTAL_CAP=2000000

def repeat_ranks(bodies,n,k,pivot,left,right):
    deck=sorted(left)+[pivot]+list(reversed(sorted(right))); ranks=set()
    for body in bodies:
        d=deck[:]; seen={body[0]}
        for c in body[1:]:
            r=d.index(c)
            if c in seen:ranks.add(r)
            d.pop(r);d.insert(k,c);seen.add(c)
    alt=list(reversed(sorted(left)))+[pivot]+sorted(right); other=set()
    for body in bodies:
        d=alt[:];seen={body[0]}
        for c in body[1:]:
            r=d.index(c)
            if c in seen:other.add(r)
            d.pop(r);d.insert(k,c);seen.add(c)
    if ranks!=other:raise AssertionError('repeat ranks depend on within-side order')
    return ranks

def first_constraints(bodies,side_lists):
    sideof={c:s for s,ls in side_lists.items() for c in ls}
    out={s:{c:[] for c in ls} for s,ls in side_lists.items()}
    for b in bodies:
        seen={b[0]}
        for c in b[1:]:
            s=sideof.get(c)
            if s is not None and c not in seen:
                U=set(side_lists[s])-seen
                out[s][c].append(sum(1<<x for x in U))
            seen.add(c)
    return out

def solve_fixed_palette(bodies,labels,side,allowed,n,k,node_cap):
    labs=sorted(labels);full=sum(1<<x for x in labs);cons=first_constraints(bodies,{side:labs})[side]
    allowed=frozenset(allowed);nodes=0;cap=False;answer=None;failed=set()
    def visit(prefix,remaining,order):
        nonlocal nodes,cap,answer
        if nodes>=node_cap:cap=True;return False
        nodes+=1
        if not remaining:answer=order[:];return True
        state=(prefix,remaining)
        if state in failed:return False
        candidates=[]
        for c in labs:
            bit=1<<c
            if remaining&bit:
                ds=[(prefix&u).bit_count() if side=='left' else n-1-(prefix&u).bit_count() for u in cons[c]]
                if all(d in allowed for d in ds):candidates.append(((-len(cons[c]),c),c))
        candidates.sort()
        for _,c in candidates:
            if visit(prefix|(1<<c),remaining^(1<<c),order+[c]):return True
            if cap:return False
        failed.add(state);return False
    found=visit(0,full,[])
    return {'status':'MATCH' if found else 'UNKNOWN' if cap else 'EXCLUDED','nodes':nodes,'order':answer,'cap':node_cap}

def literal_initial_witness(post,bodies,n,k,palette):
    if not palette:return None
    r=min(palette);initial=list(post);p=initial.pop(k);initial.insert(r,p);traces=[];used={r}
    for body in bodies:
        d=initial[:];ranks=[];states=[]
        for c in body:
            x=d.index(c)
            if x not in palette:return None
            used.add(x);ranks.append(x);d.pop(x);d.insert(k,c);states.append(list(d))
        traces.append({'ranks_all_t':ranks,'states_all_t':states,'ending_deck':d})
    return {'initial_deck_witness':initial,'rank_traces':traces,'actual_used_rankset':sorted(used)}

def subset_menu(candidates,maxsize):
    candidates=sorted(candidates)
    return [x for d in range(maxsize+1) for x in combinations(candidates,d)]

def search(case,per_palette_cap=PER_PALETTE_CAP,total_side_cap=SIDE_TOTAL_CAP,max_extra_per_side=2):
    n=case['n'];k=case['k'];m=case['inventory_m'];bodies=case['cipher_bodies'];pivot=bodies[0][0]
    labels=case['sidebit_labels'];bits=case['selected_sidebits']
    if len(labels)!=n-1 or set(labels)!=set(range(n))-{pivot}:raise ValueError('sidebit mapping invalid')
    left=[c for c,b in zip(labels,bits) if b];right=[c for c,b in zip(labels,bits) if not b]
    if len(left)!=k or len(right)!=n-k-1:raise ValueError('sidebit count invalid')
    coverage=len({c for b in bodies for c in b});R=repeat_ranks(bodies,n,k,pivot,left,right);endpoints=False
    if coverage==n and 0<k<n-1:R.update((0,n-1));endpoints=True
    base={'index':case['index'],'inventory_m':m,'cipher_label_coverage':coverage,'repeated_rank_set':sorted(R),
          'repeated_rank_support':len(R),'endpoints_forced':endpoints,'per_palette_node_cap':per_palette_cap,'total_side_node_cap':total_side_cap}
    if len(R)>m:return {**base,'status':'INVALID_SELECTED_SIDE_FOR_INVENTORY','left_total_nodes':0,'right_total_nodes':0,
       'reason':'selected-side repeated support exceeds inventory; per-side result only'}
    budget=m-len(R);maxd=min(max_extra_per_side,budget)
    lmenu=subset_menu(set(range(k))-R,maxd);rmenu=subset_menu(set(range(k+1,n))-R,maxd)
    lcache={};rcache={};lt=rt=0;unresolved=False;attempted=0;pairs=[]
    for total in range(min(2*maxd,budget)+1):
      for le in lmenu:
       for re in rmenu:
        if len(le)+len(re)==total:pairs.append((le,re))
    for le,re in pairs:
        if lt>=total_side_cap or rt>=total_side_cap:unresolved=True;break
        allowedL=(R&set(range(k)))|set(le);allowedR=(R&set(range(k+1,n)))|set(re)
        if le not in lcache:
            x=solve_fixed_palette(bodies,left,'left',allowedL,n,k,min(per_palette_cap,total_side_cap-lt));lcache[le]=x;lt+=x['nodes']
        if re not in rcache:
            x=solve_fixed_palette(bodies,right,'right',allowedR,n,k,min(per_palette_cap,total_side_cap-rt));rcache[re]=x;rt+=x['nodes']
        L=lcache[le];Q=rcache[re];attempted+=1
        if L['status']=='EXCLUDED' or Q['status']=='EXCLUDED':continue
        if L['status']=='UNKNOWN' or Q['status']=='UNKNOWN':unresolved=True;continue
        palette=set(R)|set(le)|set(re);post=L['order']+[pivot]+list(reversed(Q['order']))
        wit=literal_initial_witness(post,bodies,n,k,palette)
        if wit is None or len(palette)>m or len(wit['actual_used_rankset'])>m:continue
        return {**base,'status':'MATCH','optional_left_ranks':list(le),'optional_right_ranks':list(re),
          'rank_palette_witness':sorted(palette),'added_rank_count':len(le)+len(re),
          'minimum_additions_proven':not unresolved,'minimum_claim':'proven' if not unresolved else 'not proven; earlier capped menu item',
          'left_order':L['order'],'right_outer_to_inner_order':Q['order'],'postfirst_deck':post,**wit,
          'left_menu_tests':len(lcache),'right_menu_tests':len(rcache),'pair_menu_tests':attempted,
          'left_total_nodes':lt,'right_total_nodes':rt,'recoverability':'anonymous palette and complete compatible deck only'}
    if lt>=total_side_cap or rt>=total_side_cap or unresolved:status='UNKNOWN_NODE_CAP'
    else:status='UNKNOWN_MENU_LIMIT' if maxd<budget else 'EXCLUDED'
    return {**base,'status':status,'left_total_nodes':lt,'right_total_nodes':rt,'left_menu_tests':len(lcache),
       'right_menu_tests':len(rcache),'pair_menu_tests':attempted,'minimum_additions_proven':False,
       'reason':'bounded menu or node cap prevents a global exclusion/minimum claim'}

def tiny_factorization_validation():
    import random
    rng=random.Random(44108);cases=0
    for n in range(3,8):
      for _ in range(6):
        k=rng.randrange(1,n);pivot=rng.randrange(n);labs=[x for x in range(n) if x!=pivot];rng.shuffle(labs)
        left=labs[:k];right=labs[k:];sides={'left':left,'right':right}
        bodies=[[pivot]+[rng.randrange(n) for _ in range(9)] for _ in range(2)]
        R=repeat_ranks(bodies,n,k,pivot,left,right);cons=first_constraints(bodies,sides);mins={}
        for name,ls in sides.items():
          costs=[]
          for order in permutations(ls):
            pos={c:i for i,c in enumerate(order)};vals=set()
            for c,us in cons[name].items():
              for mask in us:
                U=[x for x in ls if mask>>x&1];q=sum(pos[x]<pos[c] for x in U if x!=c)
                v=q if name=='left' else n-1-q
                if v not in R:vals.add(v)
            costs.append(len(vals))
          mins[name]=min(costs,default=0)
        joint=[]
        for lo in permutations(left):
          for ro in permutations(right):
            total=0
            for name,order in [('left',lo),('right',ro)]:
              pos={c:i for i,c in enumerate(order)};vals=set()
              for c,us in cons[name].items():
                for mask in us:
                  U=[x for x in sides[name] if mask>>x&1];q=sum(pos[x]<pos[c] for x in U if x!=c)
                  v=q if name=='left' else n-1-q
                  if v not in R:vals.add(v)
              total+=len(vals)
            joint.append(total)
        assert min(joint)==mins['left']+mins['right']
        cases+=1
    return {'status':'PASS','cases':cases,'N_max':7}
