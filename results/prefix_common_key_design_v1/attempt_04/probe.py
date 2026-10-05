import itertools, json

def T(z,q,n): return ((q-z if z<=q else z)+1)%n

def run():
    pair_count=0; shared_preserve=0; product_collisions=[]; physical_streams=0
    for n in range(3,7):
      for a,b in itertools.permutations(range(n),2):
       pair_count+=1
       for q in range(n):
        aa,bb=T(a,q,n),T(b,q,n)
        if aa==bb: raise RuntimeError((n,a,b,q,aa))
        shared_preserve+=1
      for qa,qb in itertools.product([q for q in range(n) if q!=1],repeat=2):
       if T(a,qa,n)==T(b,qb,n) and qa!=qb:
        product_collisions.append({'N':n,'positions':[a,b],'independent_ranks':[qa,qb],'collision_position':T(a,qa,n)})
    for n in (3,4):
      for deck in itertools.permutations(range(n)):
       for ranks in itertools.product(range(n),repeat=4):
        if any(ranks[i]==1 for i in range(1,len(ranks))): continue
        d=list(deck); positions={card:i for i,card in enumerate(d)}
        for q in ranks:
         c=d[q]
         if positions[c]!=q: raise RuntimeError('position dictionary stale')
         d[:q+1]=reversed(d[:q+1]); d=[d[-1]]+d[:-1]
         positions={card:i for i,card in enumerate(d)}
         if len(set(positions.values()))!=n: raise RuntimeError('physical permutation broken')
         physical_streams+=1
    if not product_collisions: raise RuntimeError('no independent-path collision witness')
    return {'status':'PASS','shared_update_pair_states_checked':shared_preserve,'distinct_input_pair_states':pair_count,'literal_physical_prefixes_checked':physical_streams,'independent_path_collision_witness':product_collisions[0],'invariant':'Every rank q applies the same permutation T_q to every card position, so distinct card labels remain at distinct positions. Pair-state propagation must choose one shared q at each time; independently propagated per-label supports may combine incompatible q choices and admit collisions.','proposed_use':'At each global time, retain synchronous reachable position pairs per label pair under shared event-rank domains and observed emissions; filter q choices against all pair states. This is a sound common-deck necessary propagation, stronger than separate single-card return paths, but not complete deck/key recovery.'}
if __name__=='__main__': print(json.dumps(run(),indent=2))

