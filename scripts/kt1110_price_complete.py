"""Complete the same frozen price sample within the Stage2 deadline, no reselection."""
from kt1110_common import *
def main():
    elapsed=clock('stage2_price_continuation_before');original=read(R/'PRICE1110.json');rows=copy.deepcopy(original['rows'])
    partial=[v for v in rows if not v['complete']]
    if not partial:
        write(R/'PRICE_FINAL1110.json',dict(original,continuation=False));return
    pl={v['name']:v for v in read(R/'PILOT_FREEZE1110.json')['subfamilies']};remaining=max(0,int(6300-elapsed-120))
    subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/kt1110_cached_pilot.cpp'),'-o',str(G/'cached_pilot')],check=True)
    write(R/'PRICE_CONTINUATION_FREEZE1110.json',dict(rule='Complete only unexecuted positions in the original frozen1%systematic sample, same phase/source/checker/order. Cache only the physical origin circuit, which is independent of arithmetic bank. Restore every variable/name/action/source domain before each call and update all source-read references. All1000firstcontinuationcalls must agree in every certificate field with the frozen baseline before any continuation output is accepted. No new packet, seed, model or result-based selection. Retain original slower unit cost for conservative Eye forecasts. Original1800scapmeasurement retained. Continuation bound is the remaining Stage2awake allocation less120scloseout.',remaining_seconds=remaining,original_price=pin(R/'PRICE1110.json'),cache_source=pin(ROOT/'scripts/kt1110_cached_pilot.cpp'),cache_binary=pin(G/'cached_pilot'),rows=[dict(name=r['name'],resume_index=r['completed_to'],S=r['S']) for r in partial],Eye_access=False))
    checkpoint('stage2 freeze unchanged price-sample continuation within original stage deadline')
    for row in partial:
        if remaining<1:break
        name=row['name'];kind=name.split('_',1)[1];spec=pl[name];out=G/f'pilot/price_{name}';summary=G/f'pilot/price_{name}_continuation.json'
        original_binary=ROOT/row['binary_results']['path'];tail=G/f'pilot/price_{name}_tail.bin';combined=G/f'pilot/price_{name}_complete.bin'
        assert not tail.exists() and not combined.exists(),'Preserve all prior price outputs'
        try:
            subprocess.run([str(G/'cached_pilot'),str(G/'pilot/price_parent.txt'),str(G/f'{kind}_edges.txt'),str(spec['sample_phase']),str(tail),str(summary),str(remaining),str(row['S']),str(row['completed_to'])],check=True)
        except subprocess.CalledProcessError as exc:
            write(R/'KTIER_CONTROL_VERDICT1110.json',dict(verdict='KTIER_CONTROL_FAIL',stage='cache equivalence',error=repr(exc),Eye_calls=0));raise
        x=read(summary);done=x['completed_to'];seconds=row['seconds']+x['seconds'];counts=[a+b for a,b in zip(row['counts'],x['counts'])]
        import shutil
        with combined.open('wb') as dest:
            for src in [original_binary,tail]:
                with src.open('rb') as source:shutil.copyfileobj(source,dest)
        conservative_unit=max(row['unit_seconds'],seconds/done)
        row.update(completed_to=done,seconds=seconds,counts=counts,complete=x['complete'],unit_seconds=conservative_unit,actual_combined_unit_seconds=seconds/done,forecast_all_arms_and_four_nulls_seconds=conservative_unit*row['N']*15,binary_results=pin(combined),continuation=pin(summary),original_binary=pin(original_binary),tail_binary=pin(tail),original_summary=row['artifact'])
        remaining=max(0,int(6300-clock('stage2_price_continuation_progress',family=name,completed=done,S=row['S'],seconds=seconds)-120))
    write(R/'PRICE_FINAL1110.json',dict(status='COMPLETE' if all(v['complete'] for v in rows) else 'PARTIAL_STAGE2_TIME_LIMIT',rows=rows,full_forecast_seconds=sum(v['forecast_all_arms_and_four_nulls_seconds'] for v in rows),workers=1,seconds_limit=3600,contingency=1.5,Eye_read=False,original=pin(R/'PRICE1110.json'),continuation_freeze=pin(R/'PRICE_CONTINUATION_FREEZE1110.json')))
    clock('stage2_price_final_complete',complete=all(v['complete'] for v in rows));checkpoint('stage2 final unchanged one-percent sample price')
if __name__=='__main__':main()
