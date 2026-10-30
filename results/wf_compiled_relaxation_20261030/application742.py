"""One status-only Eye application, reachable only after committed power pass."""
from common742 import *
from verdict742 import *

def load_standard(path,names):
 # The same standard Node loader semantics as 736; synthetic fixture rehearsed.
 code="const fs=require('fs');const raw=JSON.parse(fs.readFileSync(process.argv[1],'utf8'));const names=JSON.parse(process.argv[2]);process.stdout.write(JSON.stringify(names.map(name=>raw.messages[name].values.slice(1))));"
 r=subprocess.run(['node','--single-threaded','--v8-pool-size=1','-e',code,str(path),json.dumps(names)],env=env(),capture_output=True,check=True)
 return json.loads(r.stdout)

def gap_compare(S,published):
 expected=gap_table(published);actual={str(g):sum(s[i]==s[i+g] for s in S for i in range(len(s)-g)) for g in range(2,13)}
 return {'status':'PASS' if actual==expected else 'MISMATCH','actual':actual,'expected':expected}

def joint_status(es):
 if not es:return 'NOT_RUN'
 if len(es)!=2:return 'UNKNOWN'
 a,b=[e['status'] for e in es]
 if {a,b}=={'SAT','UNSAT'}:raise ValueError('encoders disagree')
 return a if a==b and a in ('SAT','UNSAT') else 'UNKNOWN'

def seal_eye(base=D):
 base=pathlib.Path(base)
 save(base/'EYE_SEAL.json',{'rows_sha256':sha(base/'EYE_ROWS.json'),'plan_sha256':sha(base/'PROTOCOL_C.json'),'calls':[{'path':str(f.relative_to(base)),'sha256':sha(f)} for f in sorted((base/'generated/calls').glob('eye_*.json'))]})

def protocol(L):
 clock('stage5_protocol_before')
 assert read(D/'PILOT_SUMMARY.json')['pilot_pass'];assert (D/'STAGE4.json').exists()
 old=read(ROOT/'results/wf_public_geometry_exhaustive_20261030/FROZEN_EYE_PROTOCOL.json')
 # Source paths and names are extracted from the public protocol, never old raw dumps.
 save(D/'PROTOCOL_C.json',{'L':L,'cells':[x['id'] for x in read(G/'geometry.json')],'cap_each_encoder':30,'stage_limit':2400,'encoders':['cp742.py','cnf742.py'],'run_both_per_cell':True,'pair_status':'both SAT or both UNSAT; mixed or capped UNKNOWN; SAT/UNSAT disagreement FAILED_CONTROL','source_hashes':{n:sha(D/n) for n in ['common742.py','cp742.py','cnf742.py','application742.py','verdict742.py','THEORY_C.md']},'verdict_order':VERDICTS,'standard_loader':'raw.messages[name].values.slice(1)','published_protocol':old,'assignment_policy':'Never retrieve native satisfying assignments; never decode/score/print/save/extend them. Only statuses leave solver.','prior_information':'The common opening tree, published framing, 736 structural theorem, and committed gaps were prior facts; no held-out prediction claimed. Power gate calibrated without Eye labels.','scope':'40 cells; arbitrary decks; common resets; sole published reading; all legal alphabets','worker_threads':1})
 subprocess.run(['git','add',str(D/'PROTOCOL_C.json')],check=True);subprocess.run([PY,'-B',str(ROOT/'scripts/check_artifact_budget.py')],check=True);subprocess.run(['git','commit','-m','Freeze step 742 one-time status-only Eye protocol'],check=True)

def run(raw_path,names):
 clock('stage5_before');p=read(D/'PROTOCOL_C.json');assert read(D/'PILOT_SUMMARY.json')['pilot_pass']
 for n,h in p['source_hashes'].items():assert sha(D/n)==h
 with (D/'EYE_STARTED').open('x') as f:f.write(datetime.datetime.now(datetime.timezone.utc).isoformat()+'\n')
 start=time.monotonic();S=load_standard(raw_path,names)
 assert list(map(len,S))==LENGTHS
 receipt=gap_compare(S,read(ROOT/'results/coded_reader_cover_20261030/EYE_GAPS.json'));save(D/'GAP_RECEIPT.json',receipt)
 if receipt['status']!='PASS':
  save(D/'EYE_ROWS.json',[]);seal_eye();save(D/'FINAL.json',finalizer({'gap_mismatch':True}));clock('stage5_integrity_stop');return
 # Solver inputs remain in ignored storage. No assignments are retrieved by either encoder.
 rows=[]
 for cell in p['cells']:
  if time.monotonic()-start>=2400:es=[]
  else:
   q={'S':S,'A':41,'cell':cell,'gap':p['L']};es=[call(q,'eye_'+cell,'cp',min(30,2400-(time.monotonic()-start)))]
   if time.monotonic()-start<2400:es.append(call(q,'eye_'+cell,'cnf',min(30,2400-(time.monotonic()-start))))
  try:status=joint_status(es)
  except ValueError:
   rows.append({'cell':cell,'status':'UNKNOWN','encoders':es,'fault':'native disagreement'});save(D/'EYE_ROWS.json',rows);seal_eye();save(D/'FINAL.json',finalizer({'control_failed':True}));return
  rows.append({'cell':cell,'status':status,'encoders':es});save(D/'EYE_ROWS.json',rows)
  clock('stage5_'+cell)
 seal_eye();save(D/'FINAL.json',finalizer({'eyes':[r['status'] for r in rows]}));clock('stage5_checkpoint')
