print('765_VALIDATE_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,time,json,hashlib,ast,copy,itertools,os,platform
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from runtime749 import *
from adapter749 import install,make_case
from consumers749 import grade_text,split
from report765 import build
from control765 import finalizer,renderer,decide,size_label,equivalence_label
clock('validation_before');start=time.monotonic();c=install();groups=['DETECTION','LADDER','DOSES','EYE','M6_EQUIV','M6_LADDER','M6_EYE'];replay=[];sealed=[];late=[]
# Pin checks cover unedited imports, including grader and physical routines.
for r in read('COPY_PINS.json'):
 assert digest(D/r['copy'])==r['sha256']==digest(D.parents[1]/r['source'])
for name in ['run753.py','oracle753.py']:
 assert digest(D/name)==digest(D.parent/'low_density_discovery_20261031'/name)
identity=dict(read("CNF_BYTE_IDENTITY.json")["hashes"])
for row in read("DETECTION_ROWS.json"):
 if row.get("initial_cnf_sha256"):
  tag=str(row["tag"])
  if tag in identity:assert identity[tag]==row["initial_cnf_sha256"]
  else:identity[tag]=row["initial_cnf_sha256"]

for group in groups:
 path=D/(group+'_UNGRADED.json')
 if not path.exists():continue
 rows=json.loads(path.read_text());seal=read(group+'_OUTPUT_SEAL.json');assert len(rows)==seal['rows'];assert len({r['stem'] for r in rows})==len(rows);by={r['stem']:r for r in seal['outputs']}
 for r in rows:
  if not r.get('output'):continue
  # Counts and first-event CPU must come from the sealed emitted output.

  assert by[r['stem']]['sha256']==r['output_sha256']==digest(D/r['output']);out=read(r['output']);sealed.append(r['stem']);packet=read(f'generated/solver/packet{r["tag"]}.input.json');p=packet['params']
  assert r["classes"]==len(out["classes"]) and r["complete"]==out["complete"]
  if out["classes"]:assert r["first_class_cpu"]==out["classes"][0]["found_cpu"] and r["first_class"]==out["classes"][0]["found_seconds"]
  if group=="EYE":assert r["initial_cnf_sha256"]==identity[str(r["tag"])]

  if r.get('native_watch',{}).get('capped'):assert not out['complete']
  for v in out['classes']:
   assert v['replay_done']<=v['found_seconds']<r['cap']-.8,(r['stem'],v['found_seconds'],r['cap']);text=split(v['plaintext'],p['lengths']);key=v['key'];assert legal_key(key,p);assert physical(key,text)==packet['ciphertext']
   # Independent forward gather is written here, not called from either encoder.
   encoded=[]
   for body in text:
    cards=key['deck'].copy();ct=[]
    for token in body:ct.append(cards[key['read'][token]]);cards=[cards[key['actions'][token][x]] for x in range(key['n'])]
    encoded.append(ct)
   assert encoded==packet['ciphertext'];replay.append(dict(stem=r['stem'],text_sha256=hashlib.sha256(bytes(v['plaintext'])).hexdigest(),routines=2))
  for key in ['calibration_before','calibration_after']:
   if r.get(key):
    assert r[key]['python']['value']==1080079104 and r[key]['native']['value']=='222e41b012c0d9c602d883f191a93deffde866f0b360c8263ce2ef2801f47f40'
# Exactly six fresh plus two saved packets regenerated without looking at an Eye.
regenerated=[]
for tag in list(range(753500000,753500006))+[749200000,749200001]:
 p=read(f'generated/solver/packet{tag}.input.json');q,a,_=make_case(p['params']['n'],p['params']['a'],p['params']['m'],1,tag);data=(json.dumps(q,sort_keys=True,indent=2)+'\n').encode();h=hashlib.sha256(data).hexdigest();assert h==digest(D/f'generated/solver/packet{tag}.input.json');assert json.loads(json.dumps(a))==read(f'generated/evaluator/packet{tag}.answer.json');regenerated.append(dict(tag=tag,input_sha256=h))
assert len(regenerated)==8;save('SEED_REPLAY.json',dict(status='PASS',rows=regenerated))
# Concrete root-alignment canary uses the actual pinned grader.
truth=[0,0]*9;other=[0,1]*9;g=grade_text(truth,other,2,[2]*9);assert g['correct']==9 and g['root_correct']==9
pm=max(itertools.permutations(range(2)),key=lambda p:sum(x==p[y] for x,y in zip(truth,other)));faulty=sum(truth[i]==pm[other[i]] for i in range(1,18,2));assert faulty==0;save('ROOT_ALIGNMENT_CANARY.json',dict(status='PASS',correct_g=g['G'],correct_gr=g['G_r'],faulty_without_realignment=faulty,classification='LATE_DESCRIPTIVE strengthening; no verdict changes'))
for n in ['worker765.py','core765.py','mux765.py']:
 tree=ast.parse((D/n).read_text());assert not any(isinstance(x,ast.Constant) and isinstance(x.value,str) and any(s in x.value for s in ['generated/evaluator','generated/oracle','generated/references']) for x in ast.walk(tree))
# Genuine rebuilds from sealed serialized rows, not copying a cached verdict.
from evaluate765 import grade_group
for group,n in [("DETECTION",10),("LADDER",20),("DOSES",16),("EYE",40),("M6_LADDER",4),("M6_EYE",6)]:
 original=read(group+"_ROWS.json");assert len(original)==n;assert original==grade_group(group)
eqrows=read("M6_EQUIV_UNGRADED.json");assert len(eqrows)==16;eqchecks=[]
for row in eqrows:
 if not row.get("output"):eqchecks.append(dict(tag=row["tag"],complete=False,difference=False,status="NOT_RUN"));continue
 output=read(row["output"]);reference=read(f"generated/references/bench{row["tag"]}.json");actual=canonical(output);wanted={tuple(v["plaintext"]) for v in reference["classes"]};got={tuple(v["plaintext"]) for v in actual["classes"]};difference=not got<=wanted or output["complete"] and actual!=reference
 eqchecks.append(dict(tag=row["tag"],complete=output["complete"],difference=bool(difference),classes=len(got),expected=len(wanted),identity=actual==reference,status="PASS" if output["complete"] and actual==reference else "FAILED_CONTROL" if difference else "UNKNOWN"))
assert eqchecks==read("M6_EQUIVALENCE.json")["rows"]

summary,md=build();expected={n:read(n) for n in ['FINAL_LABEL.json','REPORT_DATA.json','FRESH_METHOD_ROWS.json','FINAL_CONTROL_LEDGER.json']};dest=D/'generated/rebuild'/str(time.monotonic_ns());dest.mkdir();assert not list(dest.iterdir())
for n,x in expected.items():(dest/n).write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
(dest/'FINAL_CONTROL_LEDGER.json.sha256').write_text(digest(dest/'FINAL_CONTROL_LEDGER.json')+'\n');label=finalizer(dest/'FRESH_METHOD_ROWS.json',dest/'FINAL_CONTROL_LEDGER.json');assert label==summary['method'];assert renderer(json.loads((dest/'FRESH_METHOD_ROWS.json').read_text()),json.loads((dest/'FINAL_CONTROL_LEDGER.json').read_text()))==renderer(read('FRESH_METHOD_ROWS.json'),read('FINAL_CONTROL_LEDGER.json'))
again,again_md=build();assert again==summary and again_md==md
for n,x in expected.items():assert read(n)==json.loads((dest/n).read_text())==x
if summary['target']:assert size_label(summary['target']['M6']['clauses'])==summary['size_label']
if (D/'M6_EQUIVALENCE.json').exists():assert equivalence_label(read('M6_EQUIVALENCE.json')['rows'])==summary['equivalence_label']
ledger=read('FINAL_CONTROL_LEDGER.json');repairs=read('REPAIRS.json');assert ledger['repairs']=={k:sum(r.get('counted',False) and r['kind']==k for r in repairs) for k in ['logic','no_value','formatting']};assert ledger['repair_log_sha256']==digest(D/'REPAIRS.json')
save('EMPTY_REBUILD.json',dict(status='PASS',directory=str(dest.relative_to(D)),canonical_json=True,markdown_identical=True,rows_asserted_before_reduction=True,verdict_tables=list(expected),label=label));save('PHYSICAL_REPLAY.json',dict(status='PASS',classes=len(replay),sealed_outputs=len(sealed),rows=replay,routines=['pinned moving-card positions','independently written forward deck gather']))
# Retain machine/package facts; no settings or unrelated processes inspected.
import pysat,ortools
save('ENVIRONMENT.json',dict(python=sys.version,platform=platform.platform(),machine=platform.machine(),pysat=pysat.__version__,ortools=ortools.__version__,python_executable=sys.executable,workers=2,threads=1,bootstrap='unchanged754 -I -S -B',watchdog='762-derived native watchdog with absolute-time conversion verified against own process_time'))
from count765 import small as count_small,target as count_target,compact_control
countchecks=[]
assert len(read("COUNTS_SMALL.json")["rows"])==4 and len(read("COUNTS_TARGET.json")["rows"])==3

for original in read("COUNTS_SMALL.json")["rows"]:
 rebuilt=count_small(original["N"],original["A"],original["m"],original["tag"])
 def stable(x):
  x=copy.deepcopy(x)
  for row in x["emitted"].values():row.pop("cpu",None);row.pop("wall",None)
  return x
 assert stable(original)==stable(rebuilt);countchecks.append(dict(N=original["N"],identical=True))
for original in read("COUNTS_TARGET.json")["rows"]:
 rebuilt=count_target(original["N"],original["A"],original["m"],original["tag"]);assert original==rebuilt;countchecks.append(dict(N=original["N"],identical=True))
assert compact_control()==read("COMPACT_COUNT_CONTROL.json")
(dest/"COUNT_VERDICTS.json").write_text(json.dumps(dict(small=[stable(x) for x in read("COUNTS_SMALL.json")["rows"]],target=read("COUNTS_TARGET.json"),compact=read("COMPACT_COUNT_CONTROL.json")),sort_keys=True,indent=2))

save("COUNT_REBUILD.json",dict(status="PASS",rows=countchecks,compact_bridge_identical=True,empty_directory=str(dest.relative_to(D))))

save('VALIDATION.json',dict(status='PASS',elapsed=time.monotonic()-start,repairs=repairs,startup_stalls=summary['startup_stalls'],checkpoint=clock('validation_checkpoint')))
before=read('generated/before_format1/REPORT_DATA.json');after=read('REPORT_DATA.json');after.pop('M6_vs_BEST',None);assert before==after;assert read('generated/before_format1/FRESH_METHOD_ROWS.json')==read('FRESH_METHOD_ROWS.json');save('FORMAT_REPAIR_AUDIT.json',dict(status='PASS',all_primary_values_identical=True,new_descriptive_table='M6_vs_BEST',label=label))
