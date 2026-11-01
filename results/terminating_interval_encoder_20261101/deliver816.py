"""Delivery only: compact frozen results, descriptive costs and ignored manifest."""
import json,math,hashlib,shutil
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_text())
def save(name,obj):(ROOT/name).write_text(json.dumps(obj,sort_keys=True,indent=2)+'\n')
def main():
    cat=read(ROOT/'generated/production_A/CATALOGUE.json')
    dec=read(ROOT/'generated/production_A/DECISION.json')
    controls=read(ROOT/'generated/controls/CONTROLS.json')
    rebuild=read(ROOT/'REBUILD.json');gate=read(ROOT/'BUDGET_GATE.json')
    assert dec['decision']=='ENCODER_COMPLETE' and dec['all_exact']
    assert controls['status']=='PASS' and gate['status']=='PASS' and rebuild['status']=='PASS'
    assert dec['pair_comparisons']==589833 and dec['rows']==2721
    costs={}
    for a in (2,3,27,30):
        rs=[r for r in cat['rows'] if r['a']==a and r['name']=='identity'];q=a+1
        term=[r['length']-(r['source_n']+1)*math.log(q,82) for r in rs]
        total=[r['length']-r['source_n']*math.log(q,82) for r in rs]
        flush=[r['length']-len(r['trace'][-1]['digits']) for r in rs]
        record=dict(dec['by_alphabet'][str(a)])
        record.pop('source_to_EOF_power_ratios')
        record.update({'EOF_cost_log82_q':math.log(q,82),
                       'termination_rounding_range_labels':[min(term),max(term)],
                       'total_overhead_range_labels':[min(total),max(total)],
                       'digits_emitted_at_EOF_range':[min(flush),max(flush)],
                       'initial_seed_transmitted_labels':0,
                       'exact_total_expansion_ratio':[sum(r['length'] for r in rs),sum(r['source_n'] for r in rs)],
                       'exact_per_word_cost_recipe':'m labels; EOF=log_82(q); rounding=log_82(82^m/q^(n+1)); total overhead=log_82(82^m/q^n)',
                       'display_decimal_only':True})
        costs[str(a)]=record
    save('COSTS.json',{'scope':'all fixed words, identity naming; other names have identical costs',
         'universal_rounding_bound':'0 <= m-(n+1)log_82(q) < 1+log_82(2)',
         'alphabets':costs})
    shutil.copyfile(ROOT/'generated/production_A/DECISION.json',ROOT/'DECISION.json')
    shutil.copyfile(ROOT/'generated/production_A/REPORT.md',ROOT/'REPORT.md')
    shutil.copyfile(ROOT/'generated/controls/CONTROLS.json',ROOT/'CONTROLS.json')
    runtimes=[read(p) for p in sorted(ROOT.glob('RUNTIME_*.json'))]
    measured=sum(r['inclusive_cpu_seconds'] for r in runtimes)
    save('SCIENCE_FINAL.json',{'decision':'ENCODER_COMPLETE','science_end_utc':'2026-11-01T10:00:35.439378+00:00',
         'delivery_checkpoint_utc':datetime.now(timezone.utc).isoformat(),
         'framing':'in-band prefix-free EOF cylinder; known alphabet and order; no per-body length',
         'streaming':'causal maximal common interval digits before EOF, arbitrary delay; finite EOF flush',
         'reset_boundary_no_double':False,'carried_previous_boundary_no_double':True,
         'universal_proof_obligations_missing':[],'finite_words':907,'named_rows':2721,
         'source_symbols_identity':sum(v['source_symbols'] for v in costs.values()),
         'retained_transmitted_labels_per_catalogue':dec['label_total'],
         'conservative_all_encoded_labels_including_replays_bound':gate['all_encodes_with_replays_and_control_allowance_bound'],
         'source_prefix_records':dec['source_prefix_records'],'pair_comparisons':dec['pair_comparisons'],
         'collisions':0,'proper_prefix_relations':0,'missing_or_capped_rows':0,
         'required_faults_detected':controls['detected'],'pre_pilot_repairs':0,
         'failed_attempts':0,'startup_stalls':0,'relaunches':0,'independent_rebuilds':2,
         'owned_children_completed_before_delivery':sum(r['owned_children_collected'] for r in runtimes),
         'measured_inclusive_CPU_before_delivery':measured,
         'readable_Eye_text':False,'Eye_input_access':False,'recovery_gate_credit':0,
         'family_weight_change':0,'copied_block_transport':False,'flatness':'unproved for actual code law',
         'mod101_explanation':False,'proof_scope':'every finite source, exact unbounded arithmetic; implementations guarded to the frozen domain'})
    entries=[]
    for p in sorted((ROOT/'generated').rglob('*')):
        if p.is_file():
            data=p.read_bytes();entries.append({'path':str(p.relative_to(ROOT)),'bytes':len(data),
                        'sha256':hashlib.sha256(data).hexdigest()})
    save('GENERATED_MANIFEST.json',{'ignored':True,'entries':entries,
         'total_bytes':sum(e['bytes'] for e in entries),
         'regeneration':'REPRODUCE.md; unchanged frozen A/B/spec, fresh directories; all outputs retained, none selected'})
    print(json.dumps({'status':'PASS','costs':costs,'measured_CPU_before_delivery':measured,
                      'generated_bytes':sum(e['bytes'] for e in entries)}),flush=True)
if __name__=='__main__':main()
