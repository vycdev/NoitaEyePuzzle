"""Run only via boot754.py with absolute Python -I -S -B."""
import os,sys,pathlib,shutil,json,hashlib,datetime
P=pathlib.Path(__file__).resolve().parent;ROOT=P.parents[1];G=P/'generated';OLD=ROOT/'results/source_budget_dose_20261030';BULK=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/source_budget_dose_20261030/generated')
G.mkdir(exist_ok=True)
for n in ('tmp','cache','pinned745/generated'): (G/n).mkdir(parents=True,exist_ok=True)
for n in ('closure','public'):shutil.copytree(BULK/n,G/'pinned745/generated'/n,dirs_exist_ok=True)
for n in ('source743.cjs','source745.cjs','machine740.cjs','worker745.cjs','SETTINGS.json','common745.py','common743.py','study745.py','study743.py','controls745.py'):
 shutil.copyfile(OLD/n,G/'pinned745'/n)
pins=[]
for q in json.loads((OLD/'AUTHENTICATION.json').read_text())['files']:
 if '/generated/closure/' in q['path'] or '/generated/public/' in q['path']:
  rel=pathlib.Path(q['path']).relative_to(OLD.relative_to(ROOT));p=G/'pinned745'/rel
  assert p.stat().st_size==q['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==q['sha256'],str(p)
  pins.append(dict(**q,copy=str(p.relative_to(ROOT))))
for p in [*(OLD/n for n in ('source743.cjs','source745.cjs','machine740.cjs','worker745.cjs','controls745.py','SETTINGS.json')),ROOT/'results/map_corner_confirm_20261031/core752.py',ROOT/'results/eye_return_ties_20261030/analysis750.py',ROOT/'results/sparse_reader_dose_20261030/common740.py']:
 pins.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
(P/'INPUT_PINS.json').write_text(json.dumps(dict(status='PASS',files=pins),indent=2)+'\n')
sys.path.insert(0,str(P))
from common757 import *
clock('stage0_start');save('START.json',dict(utc=START.isoformat(),deadline=datetime.datetime.fromtimestamp(END,datetime.timezone.utc).isoformat(),research_stop=datetime.datetime.fromtimestamp(STOP,datetime.timezone.utc).isoformat(),workers=1,python='/Users/vycdev/eyeloop/venv/bin/python',bootstrap='results/key_selected_return_20261031/boot754.py',namespace=757000000))
save('REPAIRS.json',dict(preblock_no_value=[],postblock_no_value=[],wrong_value_logic=[],formatting=[],bookkeeping=[]))
js=load(BULK/'frontier_final/jobs.json')[:8];dest=G/'saved8';dest.mkdir(exist_ok=True);save('jobs.json',js,dest)
os.environ['EDIT_NAMESPACE']='745000000'
if (dest/'packets.jsonl').exists():(dest/'packets.jsonl').unlink()
node(G/'pinned745/worker745.cjs',['run',dest/'jobs.json',dest/'packets.jsonl',time.time()+600],dest/'worker.log')
os.environ['EDIT_NAMESPACE']='757000000'
ts={q['trial'] for q in js};old={(p['trial'],p['id']):objsha(p) for p in stream(BULK/'frontier_final/packets.jsonl') if p['trial'] in ts};new={(p['trial'],p['id']):objsha(p) for p in stream(dest/'packets.jsonl')};assert old==new
stored={(r['trial'],r['id']):r for r in stream(BULK/'frontier_final/rows.jsonl')};audit=[]
for p in stream(dest/'packets.jsonl'):
 if len(audit)==32:break
 r=score(p);b=stored[p['trial'],p['id']]
 for f in (*FLOORS,'S2','E8','R','J','M','C5','component_sizes','raw','lag','opportunities','closure_status','triangle_failures'):assert r[f]==b[f],(f,r[f],b[f])
 audit.append(dict(trial=r['trial'],id=r['id'],CM=r['CM'],gates=r['gates'],S2_sum32=sum(r['lag'][:32]),E8_numerator=sum(r['lag'][:8]),R_sum_sizes=sum(r['component_sizes']),J_len=len(r['component_sizes']),M_R_minus_J=r['R']-r['J']))
save('STAGE0_REPLAY.json',dict(status='PASS',blocks=8,full_object_hashes_equal=len(old),rows=32,all_CM_gates=audit,scalar_arithmetic=dict(S2='sum lag[1:32]',E8='sum lag[1:8]/S2, undefined if S2=0',R='sum nontrivial BFS component sizes',J='number nontrivial BFS components',M='R-J',bins='sum hits / sum opportunities per 1-4,5-8,9-16,17-32,33-64',C5='five floors, no doubles, inclusive S2 45-95, bin1<=6/144,bin2>=8/144',CM='C5 and inclusive327<=R<=399 and100<=J<=122')))
names=['pins','detector','five_floors','S2','E8','five_bins','R','J','M','class_histogram','rigid_runs','nine_body_score','CM_two_sided_bands','source_window_final_invariant','inherited_repeat_budget','matched_null_join','no_pilot_pooling','arm_identity','frozen_family_label','all_kills','frontier_rank','curve_labels','verdict_labels','finalizer','renderer','whole_cohort_validator','physical_all_originals','every_null','power_exact_boundaries','bootstrap2000','empty_rebuild','slow_detector_BFS','seed_regeneration']
save('CONTROL_CHECKLIST.json',dict(items={n:dict(role='DESCRIPTIVE' if n in ('rigid_runs','class_histogram','bootstrap2000') else 'VERDICT',status='PENDING',receipt=None) for n in names}))
clock('stage0_checkpoint');save('STAGE0_CHECKPOINT.json',dict(status='PASS',seconds=time.time()-START.timestamp(),replay='STAGE0_REPLAY.json',checklist='CONTROL_CHECKLIST.json'))
