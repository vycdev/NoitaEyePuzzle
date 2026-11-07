"""Preserve the frozen UNKNOWN null outcome and correct reporting only."""
from m98_1158_common import *
def main():
    clock('final_audit_start');eyes=read(R/'EYE_VERDICTS1158.json');a=next(r for r in eyes['rows'] if r['id']=='AFFINE17');p=next(r for r in eyes['rows'] if r['id']=='PROJECTIVE13')
    assert [n['status'] for n in a['nulls']]==['UNSAT','UNSAT','UNSAT','CAPPED'] and all(n['status']=='UNSAT' for n in p['nulls'])
    calls=[json.loads(s) for s in (R/'CHILDREN1158.jsonl').read_text().splitlines()];call=next(r for r in calls if r['tag']=='eye_parentnull3_AFFINE17_decode')
    # Diagnostic facts were read once from the owned stdout and negative output
    # payload, never from an original/cached Eye input. No frozen call is retried.
    write(R/'PARENT_NULL_WATCHDOG1158.json',dict(official_frozen_status='CAPPED',interpretation='UNKNOWN, not a rejection',model='AFFINE17',parent_null_case=3,seed=1158300003,returncode=call['returncode'],wall_seconds=call['wall_seconds'],per_call_cap_seconds=300,reason='MEMORY_MONITOR_UNAVAILABLE',peak_rss_bytes=79118336,memory_cap_bytes=6*1024**3,emitted_payload_status='UNSAT',emitted_payload_first_death=153,payload_credited=False,explanation='The watchdog lost its own-child RSSquery during process termination and conservatively stopped the child. It did not hit300seconds or6GiB. The already emitted negative payload remains uncredited under the frozen return-code rule.',Eye_or_cached_input_files_reopened=0,diagnostic_logs_read=1,diagnostic_negative_payloads_read=1,solver_retries=0))
    pending=ROOT/'notes/pending/step1158_IDEAS_ROWS.md';s=pending.read_text().replace('four parent nulls UNSAT.', 'parent nulls UNSAT=3, CAPPED/UNKNOWN=1.',1);pending.write_text(s)
    note=ROOT/'notes/MARATHON98_20261107.md';s=note.read_text()
    marker='The bands are descriptive dependent controls, not an independent p-value or a selected anomaly threshold.'
    addition=' One AFFINE17 parent-null call is CAPPED/UNKNOWN because the own-child RSS monitor became unavailable after 1.952 seconds; the other seven model/null calls are UNSAT. Its already emitted UNSAT payload is not credited, and no frozen call is retried. This is not a time or memory exhaustion.'
    assert marker in s;s=s.replace(marker,marker+addition)
    s=s.replace('closeout never reopens the original or cached Eye data.','closeout never reopens original or cached Eye input bytes. One watchdog stdout and one uncredited negative output payload were read only to diagnose the conservative UNKNOWN result.')
    note.write_text(s)
    preservation=read(R/'PRESERVATION1158.json');preservation.pop('Eye_files_opened_during_closeout',None);preservation.update(Eye_input_files_opened_during_closeout=0,Eye_diagnostic_stdout_files_read=1,Eye_negative_output_payloads_read=1,Eye_solver_retries=0);write(R/'PRESERVATION1158.json',preservation)
    replay=read(R/'REPLAY1158.json');replay['returned_Eye_keys']='Every complete Stage4return was independently reencrypted before sealing. No original/cachedEyeinput was reopened at closeout. One watchdog stdout and an uncreditedUNSATpayload were read to diagnose the frozenUNKNOWNnull; no key or plaintext was emitted there and no solver call was retried.';write(R/'REPLAY1158.json',replay)
    write(R/'DELIVERY1158.json',dict(Eye_imports=1,pilots='Both2/2exact',owner_gates='Both4/4exact',Eye_parents='BothUNSAT',Eye_first_deaths=[134,164],Eye_parent_null_calls=dict(UNSAT=7,CAPPED_UNKNOWN=1),random_model_calls=dict(UNSAT=256,CAPPED=0,SAT=0),synthetic_reconstruction=dict(packets=18,characters=18486,ignored_answers_required=False),pending_Tier1_rows=16,readable_Eye_text=False,all_owned_solver_children_reaped=all(r['reaped'] for r in calls)))
    clock('final_audit_complete',Eye_parent_null_UNSAT=7,Eye_parent_null_UNKNOWN=1);checkpoint('final audit preserve UNKNOWN parent null and correct handoff')
if __name__=='__main__':main()
