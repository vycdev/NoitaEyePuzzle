"""Record external disk blocker and review eligible fallback drafts read-only."""
from cj1218_common import *

def manifest():
 files=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()]
 write(R/'GENERATED_MANIFEST1218.json',dict(root=str(G.relative_to(ROOT)),files=files,total_bytes=sum(p['bytes']for p in files),dependencies=['Python3.12stdlib','numpy only when the pilot is allowed to launch','pinned1186AppleSiliconnativebinary'],regeneration_commands=[PY+' -B scripts/cj1218_stage0.py (public-source fetch and pins; use a new authorized stage clock, preserve the committed receipts)',PY+' -B scripts/cj1218_pilot.py --freeze-only (no plant or numerical launch)',PY+' -B scripts/cj1218_guard_checks.py'],future_pilot_command=PY+' -B scripts/cj1218_pilot.py (requires >=5GiB free and a newly authorized stage budget; never reset this closed task clock)',seeds_reserved_but_unused=read(R/'RESERVATIONS1218.json')['plants'],planted_cases_generated=0,Eye_content_parsed=False))

def stage2():
 now=clock('stage2_disk_block_close')
 assert now['free_bytes']<5*1024**3,'Disk recovered: run the frozen pilot instead of recording a blocker'
 assert not (R/'PILOT_INPUT_SEAL1218.json').exists()
 curve=[dict(cap_seconds=cap,status='NOT_RUN',calls=0,solver_seconds=0,qualifying_true=None,qualifying_decoy=None,reason='DISK_BELOW_5_GIB before first numerical child; no planted inputs generated')for cap in (120,300,600)]
 x=dict(status='PILOT_INCOMPLETE1218',menu_status='MENU_UNPOWERED1218',powered=False,powered_cap=None,rungs=curve,blocker=dict(type='EXTERNAL_DISK_FLOOR',required_free_bytes=5*1024**3,observed_free_bytes=now['free_bytes'],shortfall_bytes=5*1024**3-now['free_bytes'],observed_GiB=now['free_bytes']/1024**3,task_bulk_bytes=sum(p.stat().st_size for p in G.rglob('*')if p.is_file()),no_cleanup_authorized_outside_owned_paths=True),interpretation='No power estimate or solver/model failure. No rung launched; no decoding or exclusion credit. Unknown readiness remains UNKNOWN.',plants_generated=0,solver_children=0,Eye_ciphertext_contents_read=False,stage3='NOT_ADMITTED: requires POWERED pilot; no FREEZE_JOB1218, cj1218_job.py, resume test or request permitted',pilot_freeze=pin(R/'PILOT_FREEZE1218.json'))
 write(R/'PILOT1218.json',x);write(R/'PILOT_INCOMPLETE1218.json',x);write(R/'MENU_UNPOWERED1218.json',dict(status='MENU_UNPOWERED1218',cause='PILOT_INCOMPLETE1218_EXTERNAL_DISK_FLOOR',time_curve=curve,no_solver_failure_inferred=True))
 manifest();checkpoint('stage2 disk floor blocks every pilot rung; no solver or Eye access')

def stage4():
 clock('stage4_fallback_review_before')
 reviews=[]
 for step,folder in [(1211,'marathon107_1211_20261108'),(1213,'chartsplit_1213_20261109'),(1204,'marathon106_1204_20261108')]:
  d=ROOT/'results'/folder;draft=d/f'REQUEST_DRAFT_{step}.json';x=read(draft);pilot=d/f'PILOT{step}.json';p=read(pilot)
  gates=[]
  for name in p['powered']:
   gp=d/f'GATE{step}_{name}.json'
   assert gp.exists();g=read(gp);gates.append(dict(name=name,status=g['status'],plant_successes=g['plant_successes'],nulls_complete_UNSAT=g['nulls_complete_UNSAT'],pin=pin(gp)))
  if step==1211:
   assert not x['capped_calls'] and not x['unrun_calls'];reason='Powered and gated decoders have no pending/capped recovery calls. Two optional exact-mask filter confirmations already have complete independent rejection proofs; they are not pending gated decoder runs.'
  elif step==1213:
   assert not x['capped_calls'];reason='Powered and gated decoders have no pending/capped recovery calls. The99filter-count/death diagnostics concern separate ablation relaxations, not an uncompleted gated Eye decoder call.'
  else:
   assert not p['powered'];reason='Original R pilot unpowered; replacement designs have no powered fresh R pilot or owner gate. Draft expressly requires both before an Eye job.'
  reviews.append(dict(step=step,draft=pin(draft),draft_status=x['status'],pilot=pin(pilot),powered=p['powered'],gates=gates,remaining_gated_decoder_calls=0,eligible=False,reason=reason,filter_diagnostics=len(x.get('filter_count_requests',[]))))
 assert not any(v['eligible']for v in reviews)
 write(R/'FALLBACK_REVIEW1218.json',dict(status='NO_ELIGIBLE_UNSUBMITTED_GATED_DECODER',reviews=reviews,request_draft_1218_written=False,slot='LEFT_IDLE',submitted=False,reruns=0,rule='Only a still-needed gated decoder with a powered pilot may be drafted. Do not rerun completed actual-input calls or promote legality/filter diagnostics to a decoder job.'))
 write(R/'JOBQUEUE1218.json',dict(status='IDLE_NO_ELIGIBLE_REQUEST',cribmenu_job_1218_submitted=False,accepted=False,expected_finish_utc=None,menu_size=0,cap=None,stage3_not_admitted=True,new2142='Not applicable: only check1216/1217cappedgatedEye calls if this job is accepted. Their code, bulk and calls were untouched.'))
 manifest();clock('stage4_complete');checkpoint('stage4 fallback review leaves long-job slot idle')

if __name__=='__main__':
 if sys.argv[1]=='stage2':stage2()
 elif sys.argv[1]=='stage4':stage4()
 else:raise ValueError(sys.argv[1])
