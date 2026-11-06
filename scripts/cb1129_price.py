"""End-to-end synthetic batch timing and an empirical capped-menu price."""
from cb1129_runner import *

def main():
 clock('stage2_before');assert read(R/'REPLAY1129.json')['status']=='PASS'
 write(R/'PRICE_CONTRACT1129.json',dict(before_benchmark=True,runner=pin(ROOT/'scripts/cb1129_runner.py'),binary=pin(G/'batch'),workers=1,rung=151,repeats_true=512,wrong_menus='first256real+first256decoy in unchanged1089order',parents='four historical1122synthetic gate plants / four matched strict nulls',members=40,caps=dict(true=60,wrong_null=10,nodes=10000000),end_to_end='Before input serialization through parsed output, including native launch, circuit setup, packet load, all I/O and Python adapter. No compile time.',price_rule='1.5 times largest measured end-to-end per-call mean across true, wrong, null. Apply to2198000remaining +10000replay calls. Fit85minutes; otherwise largest remaining prefix with equal decoys. Empirical forecast, not a worst-case runtime guarantee. Caps remain UNKNOWN; total runtime enforced separately.'))
 seal=read(ROOT/'results/cribshare_1122_20261106/GATE_INPUT_SEAL1122.json');members=read(R/'MEMBERS1129.json');menus={k:read(G/f'menus/{k}.json') for k in ['real','decoy']};wrong=menus['real'][:256]+menus['decoy'][:256];stats=[]
 for kind in ['true','wrong','null']:
  clock('stage2_benchmark_kind_before',kind=kind);t=time.perf_counter();blocks=[]
  for pi,p in enumerate(seal['nulls' if kind=='null' else 'cases']):
   x=read(ROOT/p['packet']['path'])
   for member in members:
    uid=member['uid'];entries=[dict(crib=x['crib'])]*512 if kind=='true' else wrong
    jobs=[dict(label=f'{kind}_p{pi}_u{uid}_c{j}',crib=e['crib'],seconds=60 if kind=='true' else 10) for j,e in enumerate(entries)];blocks.append((member['model'],x['ciphertext'],jobs))
  rows,rec=run_blocks(blocks,'benchmark_'+kind);wall=time.perf_counter()-t;caps=sum(r['status']=='CAPPED' for r in rows);assert caps==0,('PRICE_CAP',kind)
  stat=dict(kind=kind,calls=len(rows),blocks=len(blocks),wall_seconds=wall,end_to_end_per_call=wall/len(rows),native_seconds=sum(r['seconds'] for r in rows),max_native_seconds=max(r['seconds'] for r in rows),nonempty=sum(bool(r['keys']) for r in rows),caps=caps,receipt=rec);stats.append(stat);write(R/'BENCHMARK1129.json',dict(rows=stats));print('PRICE_KIND',kind,wall,wall/len(rows),flush=True)
  del rows,blocks
 per=1.5*max(s['end_to_end_per_call'] for s in stats);fit=min(5495,max(0,math.floor((5100/per-10000)/400)));forecast=(fit*400+10000)*per
 assert fit>0,'No prefix priced'
 frozen=G/'price/entries.json';write(frozen,dict(real=menus['real'][25:25+fit],decoy=menus['decoy'][25:25+fit],replay_real=menus['real'][:25],replay_decoy=menus['decoy'][:25]))
 historical=sealed1122('GATE_OUTPUT_SEAL1122.json')['rows'];oldavg=sum(r['result']['wall_seconds'] for r in historical)/len(historical)
 price=dict(status='PRICED' if fit==5495 else 'PREFIX_PRICED',per_call_seconds=per,measured_max_mean=per/1.5,safety_factor=1.5,full_remaining_calls=2198000,replay_calls=10000,full_forecast_seconds=2208000*per,frozen_entries_each=fit,frozen_calls=fit*400+10000,frozen_forecast_seconds=forecast,budget_seconds=5100,entries=pin(frozen),benchmark=pin(R/'BENCHMARK1129.json'),old1122_gate_wall_per_call=oldavg,old1122_full_forecast_seconds=oldavg*2208000,PRICED=True,qualification='Empirical synthetic end-to-end forecast. Total time bound and per-call caps still apply; no promise every future case completes.')
 write(R/'PRICE1129.json',price);write(R/'REQUEST_DRAFT_1129_READY.json',dict(status='NO_REMAINDER' if fit==5495 else 'DRAFT_ONLY_NOT_SUBMITTED',remaining_real_entries=5495-fit,equal_decoys=5495-fit,remaining_calls=(5495-fit)*400,per_call_seconds=per,price=pin(R/'PRICE1129.json'),requires='New owner/orchestrator direction if remainder exists; no external submission.'))
 clock('stage2_complete',fit=fit,per_call=per,forecast=forecast);checkpoint('stage2 synthetic end-to-end benchmark priced frozen menu prefix')
if __name__=='__main__':main()
