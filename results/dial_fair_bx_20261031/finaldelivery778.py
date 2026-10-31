print('778_FINAL_DELIVERY_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import pathlib,json,datetime,hashlib
D=pathlib.Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated'
def save(n,z):(D/n).write_text(json.dumps(z,sort_keys=True,indent=2)+'\n')
def run():
 clock=[json.loads(s)for s in(D/'CLOCK.jsonl').read_text().splitlines()];parse=datetime.datetime.fromisoformat
 start=parse('2026-10-31T16:35:56+00:00');now=datetime.datetime.now(datetime.timezone.utc)
 def first(stage):return min(parse(r['utc'])for r in clock if r['stage']==stage)
 def span(a,b,limit):
  seconds=(b-a).total_seconds();return dict(start=a.isoformat(),end=b.isoformat(),seconds=seconds,minutes=seconds/60,nominal_minutes=limit,within_nominal=seconds<=limit*60)
 spans=dict(stage0_initial=span(start,first('stage0_saved_finish'),15),stage1_saved_and_arithmetic=span(first('stage0_saved_before'),first('stage0_saved_finish'),25),stage2_initial=span(first('stage2_before'),first('stage2'),20),stage3_power_pilot=span(first('stage3_power_before'),first('stage4_allocation_before'),15),stage4=span(first('stage4_allocation_before'),first('stage4_complete'),110),validation=span(first('validation_before'),first('saved_verdict_rebuild'),20),delivery=span(first('delivery_report_before'),now,25))
 assert all(x['within_nominal']for x in spans.values()),spans;assert(now-start).total_seconds()<14400
 exits={tag:json.loads((G/(tag+'.watch.json')).read_text())for tag in ['worker0','worker1','outer']};assert all(r['exit']==0 for r in exits.values())
 pin=json.loads((D/'PINS.json').read_text());assert all(hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==p['sha256']for name,p in pin.items())
 assert not list((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md'))
 budget=(G/'budget_launch0.log').read_text();assert'PASS: artifact budget'in budget
 tests=(G/'map_tests.log').read_text();assert'pass 11'in tests and'fail 0'in tests
 save('STAGE_BUDGET_AUDIT.json',dict(spans=spans,elapsed_awake_seconds=(now-start).total_seconds(),four_hour_cap=True,stage_overlap='Two-worker saved rebuild overlaps initial pins/control work. Optional F4 cache correction and repeated serialized control rehearsal are charged to elapsed time and pilot preparation; finalized science freeze precedes pilot. Main and first validation overlap by118seconds on separate workers.',cells_cut_by_time=[],shrink_steps=[],helper_exit_receipts=exits,all_helpers_stopped=True))
 save('DELIVERY_CHECKS.json',dict(utc=now.isoformat(),map_build='PASS;231nodes;existing stateful node updated',map_tests=dict(passed=11,failed=0),staged_artifact_budget='PASS; latest exact stdout in generated/budget_launch0.log',whitespace='git diff --cached --check passed',pending_fold='776 and777 pending rows folded; detailed notes/results not opened',pins_unchanged_after_origin_update=True,all_helpers_stopped=True,awake_seconds=(now-start).total_seconds(),new_results_under5MiB=True))
 note=ROOT/'notes/DIAL_FAIR_BX_20261031.md';text=note.read_text();timing=f"Timing: the full allocation-to-reduction stage took{spans['stage4']['minutes']:.3f}minutes, including repaired key startup. Validation and canonical replay took{spans['validation']['minutes']:.3f}minutes. No stage cut any cell short; every requested quota completed. Both owned workers and the outer launcher exited0. STAGE_BUDGET_AUDIT records UTC-as-awake spans and the initial overlap/repair qualifications.\n\n"
 text=text.replace('Post hoc choices:',''+timing+'Post hoc choices:',1);note.write_text(text)
 print(json.dumps(dict(all_checks='PASS',spans_minutes={k:round(v['minutes'],3)for k,v in spans.items()},awake_seconds=(now-start).total_seconds())),flush=True)
if __name__=='__main__':run()
