"""Read-only, metadata-only decode-value queue for the next Noita long job."""
from jq1056_common import *
import subprocess

def main():
    clock('stage3_before')
    pins = []
    def load(rel):
        path = ROOT/rel
        pins.append(dict(path=rel,sha256=sha(path),bytes=path.stat().st_size))
        return read(path)
    for rel in ['notes/KALEVALA_TREE_CRIBS_20261104.md','notes/MARATHON72_NATURAL_CRIBS_20261104.md',
                'notes/FINNISH_NATURAL_CRIBS_20261104.md','notes/FINNISH_WORDSTART_CRIBS_20261104.md',
                'notes/MARATHON69_20261103.md','notes/MARATHON69_COMPLETION_20261103.md',
                'notes/HYBRID_NAMING_20261104.md','notes/FIRST_SYMBOL_FRAMING_20261104.md',
                'notes/SKELETON_FIELDS_20261104.md','notes/SKELETON_CENSUS_EYE_20261105.md',
                'notes/IDEAS.md','data/research-map.json','scripts/lj1050_requests.py']:
        pins.append(dict(path=rel,sha256=sha(ROOT/rel),bytes=(ROOT/rel).stat().st_size))
    ready = load('results/jobqueue_1056_20261105/REQUEST_DRAFT_1021_READY.json')
    price = load('results/jobqueue_1056_20261105/PRICE1056.json')
    decoys = load('results/jobqueue_1056_20261105/DECOY_RESULTS1056.json')
    gate72 = load('results/marathon72_1002_20261104/GATE_RESULT1002.json')
    eye72 = load('results/marathon72_1002_20261104/EYE_RESULT1002.json')
    load('results/marathon72_1002_20261104/PRICE1002.json')
    counts72 = load('results/marathon72_1002_20261104/COUNTS1002.json')
    draft69 = load('results/m69c_989_20261103/REQUEST_DRAFT_989.json')
    row69 = next(r for r in draft69['rows'] if r['id'] == 'M69-01')
    assert row69['status'] == 'GATED' and row69['gate_exact'] == 4
    d19 = load('results/hybrid_naming_1019_20261104/REQUEST_DRAFT_1019.json')
    d20 = load('results/first_symbol_framing_1020_20261104/REQUEST_DRAFT_1020.json')
    g20 = load('results/first_symbol_framing_1020_20261104/GATE1020.json')
    d28 = load('results/skeleton_fields_1028_20261104/REQUEST_DRAFT_1028.json')
    g28 = load('results/skeleton_fields_1028_20261104/GATE1028.json')
    assert not g28['authorized'] and d20['gate_eligible_remaining_calls'] == 0
    assert sum(a['remaining_menu_calls'] for a in d19['alphabets']) == 0
    key_decoys = [r['rank'] for r in decoys['results'] if r['status'] == 'KEY']
    candidates = [dict(id='REQUEST_DRAFT_1021_READY',eligible=True,gate='PASS4/4;8/8 negatives exhaustive EMPTY',
         unrun_eye_entries=1362,unrun_total_including_decoys=3562,
         null_emissions='0/400 authenticated Eye-parent null calls;0/8 gate negatives',
         two_worker_hours=price['replay_eye_projected_two_worker_hours'],
         two_worker_frozen_cap_hours=price['worst_case_two_worker_hours'],
         scheduler_cap_hours=40,readiness='16 canonical replays and restart/refusal/fault controls PASS',
         diagnostic1015_decoy_keys=key_decoys,
         priority_reason='Owner-directed next decode attempt; tested runnable BLK4 transport reaches a different plaintext ordering. Estimate proxy is qualified.')]
    candidates.append(dict(id='new1351_M69-01',eligible=True,gate='PASS4/4 exact;8/8 structural gate nulls empty',
         unrun_eye_entries=row69['remaining_entries'],coverage_unit='seed representatives, not menu cribs',
         null_emissions='0/8 own gate nulls;four frozen Eye-parent null windows remain to run',
         worker_hours=row69['forecast_machine_hours']+row69['forecast_null_hours'],
         two_worker_hours=None,configured_workers=1,
         readiness='Frozen gated range and command exist; requires normal package preflight before submission.',
         priority_reason='Small measured1.605-worker-hour completion of an independent source-free seeded construction.'))
    # No new1400 runnable draft is published in1002. Price only the known
    # natural-source remainder; do not invent a future null/shard policy.
    real_remaining = 486720-1000-2
    classes = eye72['arms'][0]['classes']
    rate = classes['EYE_real']['wall_seconds']/classes['EYE_real']['calls']
    parent_calls = real_remaining*2+(real_remaining+9)//10
    candidates.append(dict(id='new1400_English_Kalevala_R0_remainder',eligible=False,gate_eligible=True,
         gate='Historical1002 A27 PASS4/4 exact for its frozen submenu; remainder execution/control plan not published.',
         unrun_eye_entries=real_remaining,coverage_unit='nominal real-source ranks after1000 searched and2 reserved',
         overlap_qualification='No new cross-task crib-deduplication performed; nominal remainder is not a claim that every physical query is globally novel.',
         null_emissions='0/8400 historical Eye-parent null calls;0/1100 parent D1/D2 calls',
         historical_seconds_per_call=rate,estimated_parent_calls_with_same_decoy_ratio=parent_calls,
         parent_only_worker_hours=parent_calls*rate/3600,
         parent_only_two_worker_hours=parent_calls*rate/7200,
         priced_total_hours=None,
         readiness='Freeze exact tail ranks, D1/D2 selection and null/shard schedule, then price and validate a resumable runner before submission.',
         priority_reason='Large book-specific tail; useful after ready jobs. Parent-only extrapolation excludes unfrozen future null work.'))
    excluded = [dict(id='REQUEST_DRAFT_1019',reason='No calibrated unrun Eye entries: all3014 parent entries and12056 null calls complete with0 keys.',
                     eligible=False,unrun_eye_entries=0,priced_hours=0),
                dict(id='REQUEST_DRAFT_1020',reason='NOT_ADMITTED_POWER_FAILED;0 gate-eligible pending calls.',
                     eligible=False,unrun_eye_entries=None,priced_hours=None),
                dict(id='REQUEST_DRAFT_1028',reason='No authorized gate: A27 only2/4, A30 zero of2 run; no fitted Eye authorization. Later1034 frozen-form legality census also all empty.',
                     eligible=False,unrun_eye_entries=None,priced_hours=None)]
    # Only the specifically permitted pushed1054 REQUEST_DRAFT is inspected.
    # No1054 source, scientific receipt, generated path or unpushed clone is read.
    subprocess.run(['git','fetch','origin','main'],cwd=ROOT,check=True,capture_output=True)
    ref = subprocess.check_output(['git','rev-parse','origin/main'],cwd=ROOT,text=True).strip()
    query = subprocess.run(['git','grep','-l','-e','^',ref,'--','results/*/REQUEST_DRAFT_1054.json'],
                           cwd=ROOT,text=True,capture_output=True)
    assert query.returncode in (0,1),query.stderr
    paths54 = [p.split(':',1)[1] for p in query.stdout.splitlines()]
    pushed54 = dict(found=bool(paths54),origin_snapshot=ref,inspection='Only pushed REQUEST_DRAFT_1054.json permitted by Stage3 exception; no other1054 paths read.')
    if paths54:
        assert len(paths54) == 1
        raw = subprocess.check_output(['git','show',ref+':'+paths54[0]],cwd=ROOT)
        value = json.loads(raw)
        write(G/'PUSHED_REQUEST_DRAFT_1054.json',value)
        pushed54.update(path=paths54[0],sha256=hashlib.sha256(raw).hexdigest(),draft=value)
    write(OUT/'JOBQUEUE1056.json',dict(status='METADATA_RANKING',candidates=candidates,excluded=excluded,
         pushed1054=pushed54,inputs=pins,local_new_eye_calls=0,
         ordering_rule='1021 ready first; M69-01 next; insert1054 only if its pushed draft certifies a passed frozen gate and unrun Eye entries; English tail after a concrete remainder/null plan.',
         probability_claim='Decode-value judgment, not a calibrated success-probability ranking. Units and worker counts differ.'))
    clock('stage3_checkpoint',ready1021=True,M69_01_worker_hours=candidates[1]['worker_hours'],
          english_parent_only_two_worker_hours=candidates[2]['parent_only_two_worker_hours'],
          pushed1054=bool(paths54))

if __name__ == '__main__':main()
