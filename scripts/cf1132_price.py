"""Serial synthetic end-to-end price, including setup, loading and all I/O."""
from cf1132_runtime import *

def main():
    clock('stage2_price_before');build();menu=read(R/'MENU1132.json');menus={k:read(ROOT/menu[k]['path']) for k in ['real','decoy']};members=read(R/'MEMBERS1132.json')
    write(R/'PRICE_CONTRACT1132.json',dict(before_calls=True,runner=pin(ROOT/'scripts/cb1129_native.cpp'),adapter=pin(ROOT/'scripts/cb1129_runner.py'),binary=pin(G/'batch'),workers=1,rung=151,sample_entries_each=64,true_repeats=128,parents='Four sealed1129synthetic gate plants and four matched strict nulls; never Eye data',caps=dict(true_seconds=60,wrong_and_null_seconds=10,nodes=10000000),end_to_end='Before block/job construction and serialization through parsed output, output hashing and exact count aggregation: native launch, setup, packet load and all I/O included. Binary is copied byte-for-byte from pinned1129; no compile cost.',rule='1.5*largest measured end-to-end per-call mean among true,wrong,null *400calls per paired real+decoy entry across40members and5parents. Fit80minutes at1worker, else largest unchanged round-robin prefix. Empirical forecast, not worst-case guarantee; capsUNKNOWN and hard run time bound retained.'))
    seal=read(ROOT/'results/cribbatch2_1129_20261106/GATE_INPUT_SEAL1129.json');stats=[]
    for kind in ['true','wrong','null']:
        clock('stage2_price_kind_before',kind=kind);before=time.perf_counter();blocks=[]
        for pi,p in enumerate(seal['nulls' if kind=='null' else 'cases']):
            x=read(ROOT/p['packet']['path'])
            for member in members:
                entries=[dict(crib=x['crib'])]*128 if kind=='true' else menus['real'][:64]+menus['decoy'][:64]
                jobs=[dict(label=f'price_{kind}_p{pi}_u{member["uid"]}_e{j}',crib=e['crib'],seconds=60 if kind=='true' else 10) for j,e in enumerate(entries)]
                blocks.append((member['model'],x['ciphertext'],jobs))
        rows,rec=run_blocks(blocks,'price_'+kind);wall=time.perf_counter()-before;caps=sum(r['status']=='CAPPED' for r in rows);assert caps==0,('PRICE_CAP',kind)
        stats.append(dict(kind=kind,calls=len(rows),wall_seconds=wall,per_call_seconds=wall/len(rows),caps=caps,keys=sum(len(r['keys']) for r in rows),receipt=rec));write(R/'BENCHMARK1132.json',dict(rows=stats));print('PRICE',kind,len(rows),wall,flush=True)
    per=1.5*max(s['per_call_seconds'] for s in stats);count=len(menus['real']);fit=min(count,math.floor(4800/(400*per)));assert fit>0
    p=G/'price/entries.json';write(p,{k:menus[k][:fit] for k in ['real','decoy']});rest=G/'price/remainder.json';write(rest,{k:menus[k][fit:] for k in ['real','decoy']})
    price=dict(status='PRICED' if fit==count else 'PREFIX_PRICED',PRICED=True,rung=151,per_call_seconds=per,safety_factor=1.5,full_entries_each=count,full_calls=400*count,full_forecast_seconds=400*count*per,frozen_entries_each=fit,frozen_calls=400*fit,frozen_forecast_seconds=400*fit*per,budget_seconds=4800,entries=pin(p),remainder=pin(rest),per_source=dict(collections.Counter(e['source'] for e in menus['real'][:fit])),benchmark=pin(R/'BENCHMARK1132.json'),qualification='Synthetic empirical end-to-end forecast, one worker. Capped future calls stayUNKNOWN; no family exclusion.')
    write(R/'PRICE1132.json',price);write(R/'REQUEST_DRAFT_1132_READY.json',dict(status='NO_REMAINDER' if fit==count else 'DRAFT_ONLY_NOT_SUBMITTED',remaining_each=count-fit,remaining_calls=400*(count-fit),entries=pin(rest),price=pin(R/'PRICE1132.json'),submission='Not submitted, no external posting or scheduling; new direction required.'))
    clock('stage2_price_complete',fit=fit,forecast_seconds=price['frozen_forecast_seconds'],per_call_seconds=per);checkpoint('stage2 end-to-end synthetic price and frozen paired menu prefix')
if __name__=='__main__':main()
