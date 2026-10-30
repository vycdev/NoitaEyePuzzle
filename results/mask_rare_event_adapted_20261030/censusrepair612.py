"""Pre-controls T2 first-burst correction and exact T1 pruning audit."""
from bridge612 import *
def run():
    bs=audit();old=json.loads((P/'CENSUS.json').read_text());rows=[]
    for i in range(16):
        b=bs[i%len(bs)];seed=612001000+i;op,_=b.opening(seed);k=family(make_core(seed,b.A),'K0');other=family(make_core(seed+10000,b.A),'K0');path=packet(G/'tmp'/'census.packet',b,k,op,other)
        z=compiled(path,'census','S2','T2',33,2000000,20);rows.append(dict(unit=i,book=b.meta['book'],language=b.meta['language'],seed=seed,cell='T2/S2',**z))
    valid=[r for r in old['rows'] if r['cell']=='T1/S1']+rows
    save(P/'CENSUS.json',dict(rows=valid,correction='Before controls: copied T2 automaton admitted an initial zero-length first burst for independent keys. Corrected to require unequal tick0; all16 T2 censuses regenerated. Original superset counts retained only in generated/census_rows.jsonl and excluded from all claims. Main same-key injective fork was unaffected.'))
    complete=next(r for r in old['rows'] if r['cell']=='T1/S1' and not r['capped']);b=bs[complete['unit']%len(bs)];seed=complete['seed'];op,_=b.opening(seed);path=packet(G/'tmp'/'census.packet',b,family(make_core(seed,b.A),'K0'),op,family(make_core(seed+10000,b.A),'K0'));z=compiled(path,'census','S1','T1',25,200000000,60)
    assert not z['capped'] and z['count_by_depth']==complete['count_by_depth']
    assert np.allclose(z['mass_by_depth'],complete['mass_by_depth'],rtol=1e-12,atol=1e-30)
    save(P/'CENSUS_PRUNING_CHECK.json',dict(unit=complete['unit'],identical_integer_counts=True,maximum_mass_error=max(abs(a-b) for a,b in zip(z['mass_by_depth'],complete['mass_by_depth'])),original_nodes=complete['nodes'],optimized_nodes=z['nodes'],seconds=z['seconds']))
    clock('census_precontrol_correction_and_pruning_verified')
if __name__=='__main__':run()
