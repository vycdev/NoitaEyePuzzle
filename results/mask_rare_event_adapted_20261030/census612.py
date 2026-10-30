"""Exact finite-cohort path support; bounds and caps remain explicit."""
from bridge612 import *
def run():
    clock('census_start');bs=audit();out=[];dest=G/'census_rows.jsonl'
    for i in range(16):
        b=bs[i%len(bs)];seed=612001000+i;op,at=b.opening(seed);k=family(make_core(seed,b.A),'K0');other=family(make_core(seed+10000,b.A),'K0')
        path=packet(G/'tmp'/'census.packet',b,k,op,other)
        for cell,horizon in [('T1/S1',25),('T2/S2',33)]:
            target,source=cell.split('/');z=compiled(path,'census',source,target,horizon,200000000,20)
            row=dict(unit=i,book=b.meta['book'],language=b.meta['language'],seed=seed,cell=cell,**z);out.append(row)
            with dest.open('a') as f:f.write(canonical(row)+'\n')
            clock('census_unit',unit=i,cell=cell,capped=z['capped'],nodes=z['nodes'],leaf_count=z['count_by_depth'][-1])
    save(P/'CENSUS.json',dict(rows=out,qualification='Completed DFS counts and masses are exact for the 16 fixed outer units up to Float64 source arithmetic. Capped DFS counts/masses are lower bounds, omitted prefix mass bounds the missing event probability. A finite-cohort mean is not a proof about the full key prior.'))
    clock('census_complete')
if __name__=='__main__':run()
