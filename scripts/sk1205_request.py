"""Tested post-job request, never submitted by this research task."""
from sk1205_gate import *

def restore_assets(f):
 needed=f['pins']+f['selector_tables']
 src=read(ROOT/f['sources']['path'])
 for b in src['books']:needed.extend([b['raw'],b['body']])
 needed.extend(read(R/'READABILITY1205.json')['training'])
 restored=[]
 for x in needed:
  p=ROOT/x['path']
  if p.exists():assert pin(p)['sha256']==x['sha256'];continue
  assert x['path'].startswith('generated/sk1205/'),'Missing tracked freeze dependency'
  candidates=[ROOT.parent/'NoitaEyePuzzle'/x['path']]+[ROOT.parent/('NoitaEyePuzzle-lane'+str(i))/x['path']for i in range(2,16)]
  q=next((q for q in candidates if q.exists()and pin(q)['sha256']==x['sha256']),None);assert q,'Missing frozen public/generated asset '+x['path'];p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(q,p)
  if p.name.startswith('solver_'):p.chmod(0o755)
  restored.append(dict(source=pin(q),owned=pin(p)))
 return restored

def make(host,level):
 f=read(R/'DECODER_FREEZE1205.json');assert f['host']==host and f['level']==level
 pp=R/f'POWERED_{host}1205.json';powered=pp.exists()and read(pp)['POWERED1205'];request=dict(name='REQUEST_DRAFT_1205',status='DRAFT_NOT_SUBMITTED',host=host,level=level,admitted=powered,requires='New owner/orchestrator post-job direction; run only after m1family_1200 has finished. No current long-job submission or queue write.',decoder=pin(R/'DECODER_FREEZE1205.json'),gate=pin(R/'GATE_FREEZE1205.json'),power=pin(pp)if pp.exists()else None,runner=pin(Path(__file__)),test_command=f'{PY} scripts/sk1205_request.py test',execute_command=f'{PY} scripts/sk1205_request.py execute --owner-queue-direction SKELR1205_POSTJOB',requested_awake_limit_seconds=36000,library_threads=1,max_workers=2,memory_per_child_bytes=6*1024**3,gate_calls=8,gate_cap_seconds=1800,Eye_calls=1,Eye_parent_nulls=4,Eye_cap_seconds=3600,serial_search_seconds=32400,two_worker_search_seconds=19800,overhead_reserve_seconds=1200,formula='Gate4pairedwaves =7200s at2workers; Eye first3600s then4nulls in2waves7200s; total18000s, plus1200s overhead. Serial32400s plus1200s overhead. 36000s queue ceiling covers serial worst case.',no_gate_plants_generated=not(R/'GATE_INPUT_SEAL1205.json').exists(),Eye_bytes_read=False,stop='GateFAIL stops; any legalEyeSAT is independently replayed,ALERTed and stops; existingEyeaccessmarker blocks second actual call.')
 # Eye parent first for immediate Tier2 handling; the precise two-worker sum
 # is18000 seconds. Keep both arithmetic values explicit and tested.
 request['two_worker_search_seconds']=18000
 write(R/'REQUEST_DRAFT_1205.json',request)
 (ROOT/'notes/REQUEST_DRAFT_1205.md').write_text(f'''# REQUEST_DRAFT_1205 — not submitted

Host {host}, skeleton {level}; powered admission {powered}. This is a tested execution draft for the lane3 post-job queue, requiring a later owner/orchestrator task. No job is submitted by step1205.

The frozen owner gate needs four fresh plants and four matched structure-preserving nulls,1800seconds each, with all eight outputs sealed before answers. OnPASS it pushes FREEZE1205 before one3600second Eye decode and four3600second Eye-parent nulls. The Eye call runs first so any legal key is independently replayed and alerted immediately.

Worst search cost is32400seconds serial or18000seconds with two workers; reserve1200seconds for preparation and replay. The proposed36000second awake limit covers serial operation. The host, skeleton, solver, sources, selector, nulls, seeds and success rule are pinned in DECODER_FREEZE1205/GATE_FREEZE1205. Fresh gate plants have not been generated unless GATE_INPUT_SEAL1205 explicitly says otherwise.

Test: `{request['test_command']}`

Future execution only under new queue direction: `{request['execute_command']}`

The runner restores only pinned public/task assets into its own clone, rejects an unpowered host, retains the98%-plus-proven-equivalence rule, requires a pushedPASSfreeze before Eye bytes, and refuses a second actual-input call. Existing failed gates are never rerun.
''')
 return test()

def test():
 req=read(R/'REQUEST_DRAFT_1205.json');f=read(ROOT/req['decoder']['path']);restored=restore_assets(f)
 for x in [req['decoder'],req['gate'],req['runner']]:assert pin(ROOT/x['path'])['sha256']==x['sha256']
 assert req['gate_calls']*req['gate_cap_seconds']+(req['Eye_calls']+req['Eye_parent_nulls'])*req['Eye_cap_seconds']==req['serial_search_seconds']==32400
 assert 4*1800+3600+2*3600==req['two_worker_search_seconds']==18000
 assert req['serial_search_seconds']+req['overhead_reserve_seconds']<req['requested_awake_limit_seconds']
 assert not(R/'EYE_ACCESS1205.json').exists(),'Eye access already consumed; draft must not run again'
 from sk1205_gate_selftest import main as contract
 contract(log=False);admitted=bool(f['powered']and req['admitted']);status='PASS_ADMITTED'if admitted else'PASS_FAIL_CLOSED_UNPOWERED'
 write(R/'REQUEST_TEST1205.json',dict(status=status,runner=pin(Path(__file__)),freeze_pins_match=True,restored=restored,gate_rule_cases=6,unknown_key_gate_credit=False,no_Eye_read=True,no_job_submission=True,command_preflight=True,cap_arithmetic=True,scope='Contract, selector/replay and asset/hash preflight. No unknown-key gate search or Eye call is simulated or credited.'))
 print('REQUEST_TEST',status,flush=True);return admitted

def execute():
 assert sys.argv[2:]==['--owner-queue-direction','SKELR1205_POSTJOB'],'Explicit future queue task argument required'
 req=read(R/'REQUEST_DRAFT_1205.json')
 # This branch is never called by step1205. A future explicit queue task
 # gets its own separately recorded awake budget; original4h receipts remain.
 import sk1205_common as common
 common.START=dt.datetime.now(dt.timezone.utc);common.DEADLINE=common.START+dt.timedelta(seconds=req['requested_awake_limit_seconds']);common.CLOCK_PATH=R/'POSTJOB_CLOCK1205.jsonl'
 assert test(),'UNPOWERED_NOT_ADMITTED'
 assert workers('postjob_precheck')==2,'Post-job worker availability required; no waiting or submission'
 write(R/'POSTJOB_START1205.json',dict(utc=common.START.isoformat(),deadline=common.DEADLINE.isoformat(),owner_queue_argument=sys.argv[2:],original_step_deadline=DEADLINE.isoformat(),separate_task=True))
 if(R/'OWNER_GATE1205.json').exists():
  assert read(R/'OWNER_GATE1205.json')['status']=='PASS','Existing failed gate is final; no rerun'
 else:
  if not(R/'GATE_INPUT_SEAL1205.json').exists():generate()
  if gate()['status']!='PASS':return
 if not(R/'FREEZE_PUSHED1205.json').exists():pre_eye()
 eye()
if __name__=='__main__':
 if sys.argv[1]=='make':make(sys.argv[2],sys.argv[3])
 elif sys.argv[1]=='test':test()
 elif sys.argv[1]=='execute':execute()
 else:raise SystemExit('Unknown request command')
