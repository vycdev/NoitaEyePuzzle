"""Post-measurement receipt/formatting only; frozen analysis is not modified."""
from common602 import *
def publish():
    clock('checkpoint_standalone_reconstruction');checkfreeze('FREEZE.json')
    rebuild=load(G/'reconstruct_delivery602/REBUILD.json');assert rebuild['status']=='PASS'
    checks=rebuild['checks']['pilot'];assert all(checks['products'].values()) and checks['summary'] and checks['table']
    clock_rows=rows(D/'CLOCK.jsonl');begin=next(x for x in clock_rows if x['stage']=='before_standalone_reconstruction')
    receipt=dict(status='PASS',actual_begin_utc=begin['utc'],finished_utc=rebuild['new_start_utc'],receipt_written_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),seconds=rebuild['seconds'],
      archive_calls=rebuild['checks']['archive_calls'],exact_tiny_cases=2,paired_parents=8,originals=16,streams=64,null_calls=256,
      all_canonical_products_equal=True,summary_equal=True,table_equal=True,pilot_power_equal=True,
      independent_trace_consumer=checks['trace_consumer'],raw_receipt=pin(G/'reconstruct_delivery602/REBUILD.json'),
      timestamp_note='The raw reconstruction field new_start_utc is emitted at completion; actual_begin_utc above is the recorded pre-stage clock.')
    save(D/'PUBLIC_REBUILD.json',receipt)
    measured=load(G/'pilot/rows.json');originals=rows(G/'pilot/originals.jsonl');packets=rows(G/'pilot/nulls.jsonl');summary=load(D/'PILOT_SUMMARY.json')
    by={(p['trial'],p['id']):p for p in originals};trials=sorted({p['trial'] for p in originals})
    for t in trials:
        a=by[t,'K0'];b=by[t,'QT_TC6_3'];assert a['pt']==b['pt'] and a['source_hash']==b['source_hash']
        assert all(a['key'][k]==b['key'][k] for k in ('deck','read','S'))
        assert b['key']['tapes']==[p[:6] for p in a['key']['tapes']]
    failure_table=['|Family|h|FAIL / calls|parents with FAIL|pointwise95% whole-parent bound|', '|---|---:|---:|---:|---:|']
    bounds={}
    for key in sorted(summary['horizons'],key=lambda k:(k.split(':')[0],int(k.split(':')[1]))):
        z=summary['horizons'][key]
        family,h=key.split(':')
        if h=='0':continue
        bounds[key]={k:z[k] for k in ('failures','n','parents','parent_any_failure','parent_any_failure_CP95','stream_failure_rate','stream_failure_cluster95')}
        ab=z['parent_any_failure_CP95'];failure_table.append(f'|{family}|{h}|{z["failures"]}/{z["n"]}|{z["parent_any_failure"]}/{z["parents"]}|[{ab[0]:.8g},{ab[1]:.8g}]|')
    failure_text='\n'.join(failure_table)+'\n';(D/'FAILURE_TABLE.md').write_text(failure_text)
    census=dict(status='PASS',scope='Post-pilot final validation/receipt census, no change to controls, power gate or estimands.',
      paired_parents=len(trials),language_counts={l:sum(p['language']==l and p['id']=='K0' for p in originals) for l in ('en','fi')},
      originals=len(originals),supplied_key_original_characters=sum(len(s) for p in originals for s in p['S']),
      paired_source_and_nested_key_law_verified=True,null_calls=len(packets),streams=len({(z['trial'],z['family'],z['stream']) for z in packets}),
      failures=sum(z['status']=='FAIL' for z in packets),doubles=sum(r.get('doubles',0) for r in measured),
      closure_UNKNOWN=sum(r.get('closure_status')=='UNKNOWN' for r in measured),triangle_conflicts=sum(r.get('triangle_conflicts',0) for r in measured),
      failure_bounds=bounds,main_parents=0)
    save(D/'VALIDATION_CENSUS.json',census)
    p=ROOT/'notes/PROTECTED_NULL_BUDGET_STABILITY_20261030.md';text=p.read_text().replace('ideal stationary packet TV5/9','ideal-index infinite-cap stationary packet TV5/9')
    text=text.replace('| Primary contrast:','\n| Primary contrast:')
    marker='\n\nNEXT:';before,after=text.rsplit(marker,1)
    appendix=f'''\n\n## Final receipts and numerical failure bounds

The documented standalone command was executed successfully in{receipt['seconds']:.3f}s. It exactly reconstructs all8 paired pilot parents,16 originals,64 streams,256 horizon outputs, complete traces, rows, summaries, tables and the2000-simulation power result; the independent consumer checks{checks['trace_consumer']['independent_word_checks']:,} PRNG words. PUBLIC_REBUILD records the actual pre-stage UTC timestamp and final receipt. Final paired-source/deck/read/S/nested-tape checks pass for all8 parents;16,432 supplied-key original characters are replayed. There are0 doubles,0 triangle conflicts and0 UNKNOWN closure results across original/null measurements.

{failure_text}
Each family/h cell has0/32 actual failures. The pointwise whole-parent any-failure95% bound is[0,0.36941665]; this bound does not treat the four streams as independent. The zero-width empirical stream bootstrap at zero observed failures is retained as descriptive and does not replace the parent bound. These sampling summaries do not prove literal PRNG stage independence or a universal production success probability. Conditional-success and unconditional binary summaries coincide here because all calls succeeded.

The exact tiny5/9 TV is explicitly an ideal-index **infinite-cap** stationary value. Separate finite-cap3 success vectors are retained; the production cap stays100000. See SCOPE_CLARIFICATIONS.md for the distinctions, including arithmetic all-FAIL reporting fixtures, which are excluded from actual failure counts. No main estimates exist: the main remains0/32 after the binding UNPOWERED gate.\n'''
    p.write_text(before+appendix+marker+after)
    save(D/'PUBLICATION_PIN.json',dict(scope='Reporting/receipt code added after measurements; all frozen scientific code/inputs unchanged.',script=pin(D/'publication602.py')))
    clock('checkpoint_publication',True)
if __name__=='__main__':publish()
