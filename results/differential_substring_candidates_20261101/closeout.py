"""Post-stop administrative collection only. Never runs a decoder or a control.

Written after the required frozen control failure; not part of original science
freeze, not a repair/reseal, and not a route to main authorization.
"""
import sys, subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import ROOT,REPO,G,CAPS,SMALL,DELIVERY,entry,load,save,sha,utc,blob
entry()

def append(obj):
    with (ROOT/'CHECKPOINTS.jsonl').open('a') as f: f.write(blob(obj))

append(dict(stage='failure_closeout',phase='before',utc=utc()))
freeze=load(ROOT/'FREEZE.json')
runtime=[__import__('json').loads(line) for line in (ROOT/'RUNTIME.jsonl').read_text().splitlines()]
oracle=load(G/'oracle/receipt.json')
lawful={name:load(G/'controls'/f'{name}.receipt.json') for name in ('lawful_12fixtures','lawful_naming','lawful_actual_cap0')}
fixture=load(G/'controls/lawful_12fixtures.json')
pins={p:dict(sha256=sha((REPO/p).read_bytes()),matches=sha((REPO/p).read_bytes())==v['sha256'],git_blob=v['git_blob']) for p,v in freeze['files'].items()}
bootstrap=REPO/freeze['bootstrap']['path']
assert all(p['matches'] for p in pins.values())
assert sha(bootstrap.read_bytes())==freeze['bootstrap']['sha256']
assert len(runtime)==3 and all(r['collected'] for r in runtime)
assert runtime[-1]['stage']=='controls' and not runtime[-1]['pass_gate']
assert all(v['pass_gate'] for v in lawful.values())
assert not any((G/n).exists() for n in ('cold_a','cold_b','mutant1','mutant2','main_a','main_b'))
assert not (ROOT/'MAIN_AUTHORIZATION.json').exists()

# The controls' in-memory final meter died with the exception. Fund the ENTIRE
# frozen SMALL envelope, including all unexecuted controls. No observed-cost rescue.
charged={k:oracle['meter'][k]+SMALL[k]+DELIVERY[k] for k in CAPS}
cpu=sum(r['child_cpu']+r['supervisor_cpu'] for r in runtime)+300+20+3
assert all(charged[k]<=CAPS[k] for k in CAPS) and cpu<900
hist={}
for row in lawful['lawful_12fixtures']['consumer']['rows']:
    key=str(row['distinct']); hist[key]=hist.get(key,0)+1
free=next(row for row in fixture['rows'] if row['query']['id']=='fixture:ambiguous')
unique=next(row for row in fixture['rows'] if row['query']['id']=='fixture:unique')
suffix=next(row for row in fixture['rows'] if row['query']['id']=='fixture:suffix')
evidence=dict(fixture_histogram=hist,fixture_initial_multiplicity=15,
              ambiguity=dict(query=free['query'],paths=free['paths'][:2]),
              unique=dict(query=unique['query'],candidates=unique['candidates']),
              carried_suffix=dict(query=suffix['query'],candidates=suffix['candidates'],grammar_paths=[p['grammar'] for p in suffix['paths']]))
save(ROOT/'LAWFUL_RECEIPTS.json',dict(routes=lawful,evidence=evidence,qualifier='Pre-failure controls only; not the 416-row pilot or main.'))
save(ROOT/'ORACLE_RECEIPT.json',oracle)

raw_commit=subprocess.check_output(['git','cat-file','commit',freeze['raw_git_commit']],cwd=REPO)
(ROOT/'ORIGINAL_COMMIT.txt').write_bytes(raw_commit)
assert __import__('hashlib').sha1(b'commit '+str(len(raw_commit)).encode()+b'\0'+raw_commit).hexdigest()==freeze['raw_git_commit']

files=[]
for p in sorted(G.rglob('*')):
    if p.is_file(): files.append(dict(path=p.relative_to(ROOT).as_posix(),bytes=p.stat().st_size,sha256=sha(p.read_bytes())))
save(ROOT/'GENERATED_MANIFEST.json',dict(utc=utc(),files=files,total_bytes=sum(f['bytes'] for f in files)))
result=dict(utc=utc(),status='FAILED_REQUIRED_CONTROL_STOP',main_authorized=False,
            original_freeze=freeze['raw_git_commit'],original_freeze_utc=freeze['utc'],
            original_commit_raw_sha256=sha(raw_commit),source_pins=pins,bootstrap_matches=True,
            oracle=oracle,lawful_routes=3,fault_routes_completed=0,first_fault='reset_s0',
            failure='StopIteration at common.observe: fault mutates paths without regrouping candidates; report assembly crashes before serialization/parser/C.',
            full_domain=dict(planned_tiny=320,planned_native=96,planned_total=416,executed_full_pilots=0,executed_full_mutants=0,executed_main=0,executed_full_rebuild=0),
            remaining_controls='All 19 fault controls incomplete: first crashes during construction, 18 never started.',
            not_reached=['cold_A','cold_B','full_M1','full_M2','pilot_compare','postpilot_forecast','independent_Node_forecast','main_authorization','main_A','main_B','main_compare','frozen_success_delivery'],
            accounting_qualification='Control final meter unavailable after crash. Whole frozen SMALL allowance charged; exact control occurrence/coordinate totals UNKNOWN. Whole DELIVERY allowance charged, including this collector and final Git/editorial work.',
            measured_oracle=oracle['meter'],charged_inclusive=charged,caps=CAPS,accounting_within_caps=all(charged[k]<=CAPS[k] for k in CAPS),
            child_cpu=sum(r['child_cpu'] for r in runtime),supervisor_cpu=sum(r['supervisor_cpu'] for r in runtime),conservative_cpu=cpu,
            children=len(runtime),collected=sum(r['collected'] for r in runtime),unexpected_child_failures=1,
            stalled=0,relaunches=0,repairs=0,descendants=0,readable_eye_text=False,eye_input_access=False,
            generated_files=len(files),generated_bytes=sum(f['bytes'] for f in files),fixture_histogram=hist,
            closeout_source_sha256=sha(Path(__file__).read_bytes()),science_frozen_sources_unchanged=True)
save(ROOT/'RESULTS.json',result)
seals={n:dict(bytes=(ROOT/n).stat().st_size,sha256=sha((ROOT/n).read_bytes())) for n in ('FREEZE.json','RESULTS.json','LAWFUL_RECEIPTS.json','ORACLE_RECEIPT.json','GENERATED_MANIFEST.json','ORIGINAL_COMMIT.txt','STATIC_AUDIT.json','NODE_PREFLIGHT.json','RUNTIME.jsonl')}
save(ROOT/'DELIVERY_SEAL.json',dict(utc=utc(),status='FAILED_REQUIRED_CONTROL_STOP',files=seals,original_freeze=freeze['raw_git_commit']))
append(dict(stage='failure_closeout',phase='after',utc=utc(),science_status='FAILED_REQUIRED_CONTROL_STOP',collection_complete=True))
print(blob(dict(status=result['status'],cpu=cpu,charged=charged,children=len(runtime),generated_bytes=result['generated_bytes'],source_pins_match=True)))
