"""Finish bounded census, preserving all lower/upper bounds without IID substitution."""
from bridge612 import *
def run():
    bs=audit();rows=json.loads((P/'CENSUS.json').read_text())['rows'];more=[]
    for row in rows:
        if row['cell']!='T1/S1' or not row['capped']:continue
        if time.time()-START['epoch']>1800:break
        b=next(b for b in bs if b.meta['book']==row['book']);seed=row['seed'];op,at=b.opening(seed);k=family(make_core(seed,b.A),'K0');other=family(make_core(seed+10000,b.A),'K0')
        path=packet(G/'tmp'/'census.packet',b,k,op,other);z=compiled(path,'census','S1','T1',25,200000000,60)
        item=dict(unit=row['unit'],book=b.meta['book'],language=b.meta['language'],seed=seed,cell='T1/S1',**z);more.append(item)
        with (G/'census_retry_rows.jsonl').open('a') as f:f.write(canonical(item)+'\n')
        clock('census_resolution',unit=row['unit'],capped=z['capped'],nodes=z['nodes'],leaf_count=z['count_by_depth'][-1])
    best={r['unit']:r for r in rows if r['cell']=='T1/S1'}
    best.update({r['unit']:r for r in more});t1=[best[u] for u in range(16)];t2=[r for r in rows if r['cell']=='T2/S2'];N=len(t1)
    # For a finite key, every full T1 path consists of8unequal token pairs and17shared tokens.
    # The source-only bound also bounds all physical-support paths, including unvisited ones.
    for r in t1:
        A=next(b.A for b in bs if b.meta['book']==r['book']);r['certified_count_lower']=r['count_by_depth'][-1];r['certified_count_upper']=r['count_by_depth'][-1] if not r['capped'] else str((A*(A-1))**8*A**17)
        r['certified_mass_interval']=[r['mass_by_depth'][-1],min(1.,r['mass_by_depth'][-1]+r['omitted_prefix_mass_upper'])]
    lower=sum(r['certified_count_lower'] for r in t1)/N;upper=sum(int(r['certified_count_upper']) for r in t1)/N
    classification='SUPPORT_THIN' if upper<.01 else 'SUPPORT_ADEQUATE' if lower>=.01 else 'UNPOWERED_CENSUS'
    q=(1/83)**17*(82/83)**7
    result=dict(classification=classification,T1=dict(units=N,exact_units=sum(not r['capped'] for r in t1),rows=t1,empirical_expected_paths_interval=[lower,upper],outer_units_for_one_expected_path_interval=[1/upper if upper else None,1/lower if lower else None],iid_log10_mass=math.log10(q),retired=classification=='SUPPORT_THIN'),T2=dict(units=16,rows=t2,empirical_expected_paths_lower=sum(r['count_by_depth'][-1] for r in t2)/16,qualification='Full-horizon supported paths include free continuations after absorbing acceptance; a large count does not establish large source mass.'),population_qualification='These are certified bounds for the fixed16-key census mixture, not a universal prior theorem. Exact zero for one key does not imply zero under new keys. IID coincidence arithmetic is not a physical-key upper bound.')
    save(P/'CENSUS_RESULT.json',result)
    # First5tick exact physical control. Mid-depth independent prefix all4first unequal ticks:
    # enormous source support and iid benchmark(82/83)^4, conditioned fork version(82/83)^3.
    save(P/'CENSUS_SELECTION.json',dict(exact_physical_prefix_depth=5,mid_depth=dict(horizon=6,target='PREFIX',source='S1',iid_benchmark=(82/83)**4/83**2,conditional_fork_benchmark=(82/83)**3/83**2,unit_count=64,minimum_expected_paths=100),selected_before_controls=True,certified_mid_prefix_count_lower_mean=sum(r['count_by_depth'][6] for r in t1)/16,classification=classification))
    clock('census_final_checkpoint',classification=classification,exact_t1_units=result['T1']['exact_units'])
if __name__=='__main__':run()
