print('DELIVERY_818',flush=True)
"""Receipt copying, descriptive costs and own generated manifest only."""
import json,hashlib,math,time
from pathlib import Path
from datetime import datetime,timezone
import pipeline818 as P
D=Path(__file__).resolve().parent
cat=json.loads((D/'generated/main_a_v1/CATALOGUE.json').read_bytes())
summary=json.loads((D/'generated/main_a_v1/SUMMARY.json').read_bytes())
controls=json.loads((D/'generated/controls_v1/CONTROLS.json').read_bytes())
pilot=json.loads((D/'CHECKPOINT_pilot.json').read_bytes())
comparison=json.loads((D/'CHECKPOINT_compare.json').read_bytes())
historical=json.loads((D/'HISTORICAL_COMPARISON.json').read_bytes())
(D/'CONTROLS.json').write_bytes(P.serial(controls))
(D/'SUMMARY.json').write_bytes(P.serial(summary))
(D/'DECISION.json').write_bytes((D/'generated/main_a_v1/DECISION.json').read_bytes())
(D/'REPORT.md').write_bytes((D/'generated/main_a_v1/REPORT.md').read_bytes())
by={}
for a in (2,3,27,30):
    rows=[r for r in cat['rows'] if r['a']==a and r['name']=='identity']
    rounding=[len(r['labels'])-(len(r['source'])+1)*math.log(a+1,82) for r in rows]
    # Exact powers verify the length inequality; decimals are displays only.
    assert all(r['N']>=r['cost']['q_power'] and r['N']<164*r['cost']['q_power'] for r in rows)
    by[str(a)]={'words':len(rows),'source_symbols':sum(len(r['source']) for r in rows),
               'labels':sum(len(r['labels']) for r in rows),
               'length_min':min(len(r['labels']) for r in rows),'length_max':max(len(r['labels']) for r in rows),
               'eof':sum(r['cost']['eof_labels'] for r in rows),'max_bits':max(r['bits'] for r in rows),
               'rounding_min_display':min(rounding),'rounding_max_display':max(rounding)}
(D/'COSTS.json').write_bytes(P.serial({'by_alphabet':by,'universal_rounding_upper_display':1+math.log(2,82),
    'display_only_floating_point':True,'exact_row_inequality':'Q<=82^m<164Q',
    'cost_separation':'EOF log82(q); rounding m-(n+1)log82(q); law mismatch n log82(q/a); EOF flush includes delayed information'}))
receipts=[json.loads(p.read_bytes()) for p in D.glob('RUNTIME_*.json')]
labels=[json.loads(p.read_bytes()) for p in D.glob('LABELS_*.json')]
measured=sum(r['inclusive_cpu_seconds'] for r in receipts)
start=json.loads((D/'START.json').read_bytes())
result={'verdict':comparison['verdict'] if not historical['differences'] else 'SCOPED_CORRECTION',
        'utc':datetime.now(timezone.utc).isoformat(),'awake_seconds':time.monotonic()-start['monotonic'],
        'rows':summary['rows'],'sources':summary['source_cases'],'pairs':summary['pair_comparisons'],
        'collisions':len(summary['collisions']),'proper_prefixes':len(summary['proper_prefixes']),
        'labels_per_catalogue':summary['labels'],'pre_eof':summary['pre'],'eof_flush':summary['eof'],
        'emitted_labels_including_replays_controls_historical':sum(r['labels'] for r in labels),
        'analytic_emission_bound':controls['analytic_budget']['total_bound'],
        'max_retained_bits':summary['max_bits'],'compared_bytes':comparison['compared_bytes'],
        'owned_byte_differences':comparison['differences'],'historical_differences':historical['differences'],
        'production_faults_detected':sum(r['expected']=='FAILED_CONTROL' for r in controls['recipes']),
        'no_change_companions':sum(r['expected']=='PASS' for r in controls['recipes']),
        'pilot_forecast_cpu':pilot['inclusive_cpu_forecast'],'pre_pilot_repairs':0,'production_attempts':1,
        'late_scientific_repairs':0,'supervised_inclusive_cpu_through_prior_stages':measured,
        'preparation_charge_seconds':30,'delivery_allowance_seconds':60,
        'conservative_cpu_before_live_delivery_tail':measured+90,
        'prior_own_children_started':len(receipts),'prior_own_children_collected':sum(r['collected'] for r in receipts),
        'startup_stalls':sum(r['startup_stall'] for r in receipts),'relaunches':sum(r['relaunches'] for r in receipts),
        'Eye_access':False,'readable_Eye_text':False,'recovery_credit':0,'family_points':0,
        'independent_check_cadence':'This scoped audit completes; no historical protocol regrading.',
        'delivery_runtime_note':'RUNTIME_delivery.json is added only after this live worker exits/collects; FINAL_ACCOUNTING.json includes it.'}
(D/'AUDIT_FINAL.json').write_bytes(P.serial(result))
entries=[]
# Own subtree only; no discovery of any historical input tree or other lane.
for p in sorted((D/'generated').rglob('*')):
    if p.is_file() and p.name!='delivery.log':
        data=p.read_bytes(); entries.append({'path':str(p.relative_to(D)),'bytes':len(data),
                                           'sha256':hashlib.sha256(data).hexdigest()})
(D/'GENERATED_MANIFEST.json').write_bytes(P.serial({'ignored':True,'entries':entries,
    'total_bytes':sum(r['bytes'] for r in entries),'excluded_live_log':'generated/delivery.log',
    'regeneration':'REPRODUCE.md; frozen faabcfa2; no external inputs'}))
print(P.serial(result).decode(),flush=True)
