"""Post-outcome delivery audit only. No construction, C, repair or scientific rerun.

This intentionally records a failed accounting-proof gate; observed small file
sizes do not repair the prospective proof or refund any frozen allowance.
"""
import hashlib, json, time
from datetime import datetime, timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parent
began=time.process_time()

def read(path):
    raw=path.read_bytes()
    def pairs(items):
        obj={}
        for k,v in items:
            if k in obj: raise ValueError('duplicate-key')
            obj[k]=v
        return obj
    return json.loads(raw,object_pairs_hook=pairs)

freeze=read(ROOT/'FREEZE.json')
for item in freeze['files']:
    assert hashlib.sha256(Path(item['path']).read_bytes()).hexdigest()==item['sha256']
manifest=read(ROOT/'BULK_MANIFEST.json')
for item in manifest['files']:
    raw=(ROOT/item['path']).read_bytes()
    assert len(raw)==item['size'] and hashlib.sha256(raw).hexdigest()==item['sha256']
ledger=[json.loads(line) for line in (ROOT/'CLOCK_CHILDREN.jsonl').read_text().splitlines()]
assert len(ledger)==12 and all(row['collected'] for row in ledger)
physical=[]; verification_arrays=0; total_forward=0; comparisons=read(ROOT/'COMPARE.json')
for label in ('pilotA','pilotB','M1','M2','mainA','mainB'):
    report=read(ROOT/'generated'/label/'report.json')
    V=report['summary']['events']; K=sum(len(row['source']) for row in report['rows'])
    prefix=sum(2*row['physical']['first_failure'][0] for row in report['rows'] if row['physical']['first_failure'] is not None)
    inverse_extra=sum(len(row['physical']['wire']) for row in report['rows'] if row['inverse']['valid'] and not row['inverse']['source_equal'])
    forward=3*V+K+prefix+inverse_extra
    calls=4*len(report['rows'])+2*sum(row['physical']['first_failure'] is not None for row in report['rows'])+sum(row['inverse']['valid'] and not row['inverse']['source_equal'] for row in report['rows'])
    c_arrays=3*sum(len(row['physical']['wire'])+len(row['physical']['original'])+len(row['copy']['wire'])+
        len(row['inverse']['letters'])+len(row['inverse']['replay'])+len(row['reset']['wire']) for row in report['rows'])
    total_forward+=forward; verification_arrays+=c_arrays
    physical.append(dict(label=label,primary_two_envelope_events=V,reset_emissions=K,
        failing_state_prefix_emissions=prefix,conditional_inverse_replay_emissions=inverse_extra,
        forward_emissions_including_all_physical_repeats=forward,physical_constructor_calls=calls,
        event_array_entries_checked_by_three_C_passes=c_arrays,
        phase_rows_checked_by_three_C_passes=3*sum(len(row['orbit']['phase']) for row in report['rows']),
        actual_law_divisor_candidates_checked_by_three_C_passes=3*sum(row['physical']['actual_period']['candidate_checks'] for row in report['rows'])))
B=read(ROOT/'mainA_SEAL.json')['report_bytes']; Q=comparisons['total_bytes']
# Even this deliberately incomplete lower bound exceeds the paper's fourteen
# report equivalents: initial serialization + 3 strict parses, all projection
# serializations, their SHA inputs, comparison reads, comparison parses.
# It leaves out several I/O writes, hash reads, receipts, delivery and preparation.
minimum_accounted=4*B+4*Q
assert minimum_accounted>14*B
result=dict(status='STOP_ACCOUNTING_PROOF_INCOMPLETE',utc=datetime.now(timezone.utc).isoformat(),
    final_scientific_credit='The theorem/certificates and physical comparisons stand; the frozen accounting gate and dependent main are uncredited.',
    reason='PROTOCOL.md states at most 14 report-equivalent processed-byte passes, but the literal call graph has at least 4B+4Q bytes before omitted writes/hash reads/receipts/preparation/delivery. STATIC validates a stated total, not that full call graph.',
    B_report_bytes=B,Q_stream_bytes=Q,lower_bound_bytes=minimum_accounted,claimed_14B_bytes=14*B,
    lower_bound_report_equivalents=minimum_accounted/B,
    actual_sizes_do_not_refund_or_repair=True,frozen_sources_unchanged=True,repair_retry_reseal_domain_change=False,
    dependent_main_already_ran=True,dependent_main_credit=False,automatic_delivery_success_superseded=True,
    raw_automatic_receipts_preserved=['STATIC.json','FORECAST.json','DELIVERY.json'],
    failed_stage_allowance='Full original fixed600 CPU/200000record/30000000coordinate/40000000scalar/900000000byte provision retained; no observed-cost refund.',
    physical=physical,total_forward_emissions_including_repeats=total_forward,
    total_three_C_event_array_checks=verification_arrays,primary_emissions_all_six=6*physical[0]['primary_two_envelope_events'],
    owned_child_handles=len(ledger),collected_child_handles=sum(x['collected'] for x in ledger),
    observed_supervised_cpu=sum(x['child_cpu']+x['supervisor_cpu'] for x in ledger),
    charged_inclusive_cpu_seconds=1080,initial_funded_cpu_seconds=1880,
    remaining_stages_unrun='No further scientific stage, repair, new main or follow-up is run after this audit failure.',
    audit_cpu=time.process_time()-began)
(ROOT/'ACCOUNTING_AUDIT.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
(ROOT/'accounting_audit_METER.json').write_text(json.dumps(dict(stage='post_outcome_accounting_audit',success=False,
    cpu=time.process_time()-began,full_fixed_allowance_retained=True,utc=result['utc']),sort_keys=True,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k not in ('physical','raw_automatic_receipts_preserved')},sort_keys=True))
