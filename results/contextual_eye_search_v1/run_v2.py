"""Gated EN/FI saved-representation search. Never opens input before review PASS and STARTED."""
from datetime import datetime,timezone
import hashlib,importlib.util,json,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
MENU=OUT/'MENU_v2.json';PREP=OUT/'PREPARED_v2b.json'
BASE=ROOT/'results/recency_language_trial_v1/baseline.exe';SOFT=ROOT/'results/soft_recency_search_attempt02/soft_recency_anneal.exe';REF=ROOT/'results/contextual_lexical_trial_v1/contextual_refiner.exe'
WEIGHTS={'EN':ROOT/'results/recency_language_trial_v1/case_01.weights.txt','FI':ROOT/'results/recency_language_trial_v1/case_02.weights.txt'}
REP=ROOT/'results/coordinate_order_eye_v1/REPRESENTATION.json'
def sha(b):return hashlib.sha256(b).hexdigest()
def save(name,obj):
 with (OUT/name).open('x',encoding='utf-8',newline='\n') as f:json.dump(obj,f,ensure_ascii=False,indent=2,allow_nan=False);f.write('\n')
def review_pass(path):
 review_path=Path(path)
 if not review_path.is_absolute():review_path=(ROOT/review_path).resolve()
 if not review_path.exists():raise RuntimeError('Review artifact missing; no STARTED record or saved-input access.')
 d=json.loads(review_path.read_bytes())
 if d.get('status')!='PASS':raise RuntimeError('Review artifact status is not exactly PASS; no STARTED record or saved-input access.')
 return review_path,d
def pincheck(doc):
 for row in doc['pins']: assert sha((ROOT/row['path']).read_bytes())==row['sha256'],row['path']
def start(review_arg):
 review_path,review=review_pass(review_arg)
 if (OUT/'STARTED_v2.json').exists():raise RuntimeError('STARTED_v2 already exists; preserve existing attempt and version separately.')
 prepared=json.loads(PREP.read_bytes());pincheck(prepared)
 assert sha(MENU.read_bytes())==prepared['menu_sha256']
 meta=json.loads((ROOT/'results/coordinate_order_eye_v1/RESULT.json').read_bytes())
 assert meta['representation_sha256']==prepared['representation_sha256']
 # Pin review record and current menu; only after review PASS may this gate be crossed.
 review_rel=review_path.relative_to(ROOT).as_posix()
 record={'utc':datetime.now(timezone.utc).isoformat(),'status':'FROZEN_AFTER_INDEPENDENT_REVIEW_BEFORE_SAVED_INPUT_ACCESS','pins':prepared['pins']+[{'path':'results/contextual_eye_search_v1/PREPARED_v2b.json','sha256':sha(PREP.read_bytes())},{'path':'results/contextual_eye_search_v1/MENU_v2.json','sha256':sha(MENU.read_bytes())},{'path':review_rel,'sha256':sha(review_path.read_bytes())}],
 'expected_representation_sha256':meta['representation_sha256'],'representation_path':'results/coordinate_order_eye_v1/REPRESENTATION.json','review_path':review_rel,'review_record_sha256':sha(review_path.read_bytes()),'review_status':review['status'],'menu_sha256':sha(MENU.read_bytes()),'truth_access':False}
 save('STARTED_v2.json',record);print('FROZEN_REVIEW_PASS_NO_INPUT_READ')
def getstarted():
 s=json.loads((OUT/'STARTED_v2.json').read_bytes());review_path,review=review_pass(s['review_path']);assert sha(review_path.read_bytes())==s['review_record_sha256'];pincheck(s);return s
def load_rep(s):
 # This is the first saved representation open; getstarted enforces review PASS and STARTED first.
 raw=REP.read_bytes();assert sha(raw)==s['expected_representation_sha256']
 d=json.loads(raw);assert [r[0] for r in d['body_rows']]==['east1','west1','east2','west2','east3','west3','east4','west4']
 assert [len(r[1]) for r in d['body_rows']]==[98,102,117,101,136,123,118,119]
 assert all(type(x) is int and 0<=x<83 for r in d['body_rows'] for x in r[1])
 assert len({x for r in d['body_rows'] for x in r[1]})==83
 return raw,d
def maps_from(obj,out):
 if isinstance(obj,dict):
  m=obj.get('map')
  if isinstance(m,list) and len(m)==83 and all(type(x) is int for x in m):out.append(m)
  for v in obj.values():maps_from(v,out)
 elif isinstance(obj,list):
  for v in obj:maps_from(v,out)
def model_payload(lang,alphabet,bodies,maps):
 ctx=ROOT/'results/context_search_trial_v1';tag=lang.lower()
 sp=importlib.util.spec_from_file_location('ctxmodel',OUT/'contextual_model_v2.py');mod=importlib.util.module_from_spec(sp);sp.loader.exec_module(mod)
 cm=mod.load_json(ctx/f'{tag}.ngram.json.gz');old=json.loads((ROOT/f'results/lexical_selection_diagnostic_v1/{tag}_token_probabilities.json').read_bytes())
 wb=mod.wb_class()(cm);words,meta=mod.recover_word_distribution(old,wb,alphabet);ids={c:i for i,c in enumerate(alphabet)}
 rows=cm['counts'];ls=[f'{len(alphabet)} {len(rows)}']
 for row in rows:
  t=row['tokens'];ls.append(str(len(t))+' '+' '.join(map(str,t))+' '+str(row['count']))
 ls.append(str(len(words)))
 for w,q in words.items():ls.append(str(len(w))+' '+' '.join(str(ids[c]) for c in w)+' '+format(q,'.17g'))
 ls.append(str(len(bodies)))
 for b in bodies:ls.append(str(len(b))+' '+' '.join(map(str,b)))
 ls.append(str(len(maps)))
 for m in maps:ls.append(' '.join(map(str,m)))
 return ('\n'.join(ls)+'\n').encode('ascii'),meta
def run_case(cid):
 s=getstarted();menu=json.loads(MENU.read_bytes());case=next(c for c in menu['cases'] if c['case_id']==cid);lang=cid;A=len(case['alphabet'])
 if (OUT/f'EXECUTION_{cid}_v2.json').exists():raise RuntimeError('Case execution marker already exists; preserve attempt and version separately.')
 save(f'EXECUTION_{cid}_v2.json',{'utc':datetime.now(timezone.utc).isoformat(),'status':'STARTED_AFTER_REVIEW_BEFORE_SAVED_INPUT_OPEN','protocol_sha256':sha((OUT/'STARTED_v2.json').read_bytes()),'representation_expected_sha256':s['expected_representation_sha256'],'language':cid,'seed':case['seed'],'review_record_sha256':s['review_record_sha256']})
 raw,representation=load_rep(s);bodies=[r[1] for r in representation['body_rows']]
 source_digest=sha(raw);weight=WEIGHTS[lang].read_text(encoding='ascii')
 payload=(f'HOMOPHONIC_ANNEAL_V1\n{A}\n{case["seed"]} 12 200000\n20 0.05 0.2\n'+weight+'8 0\n'+''.join(str(len(b))+' '+' '.join(map(str,b))+'\n' for b in bodies)).encode('ascii')
 records={};t0=time.monotonic()
 for label,exe in [('baseline',BASE),('soft',SOFT)]:
  t=time.monotonic();rawpath=OUT/f'{label}_{cid}_v2.stdout'
  try:
   proc=subprocess.run([str(exe)],input=payload,capture_output=True,timeout=60,cwd=ROOT)
   with rawpath.open('xb') as f:f.write(proc.stdout)
   obj={'status':'COMPLETE' if proc.returncode==0 else 'UNKNOWN_EXECUTION_ERROR','returncode':proc.returncode,'stderr':proc.stderr.decode(errors='replace'),'stdout_sha256':sha(proc.stdout)}
   if proc.returncode==0:
    try:
     candidate=json.loads(proc.stdout);assert candidate.get('seed')==case['seed'] and candidate.get('restarts')==12 and candidate.get('proposals_per_restart')==200000 and len(candidate.get('restart_results',[]))==12
     obj['candidate']=candidate
    except (ValueError,AssertionError,TypeError,AttributeError) as e:obj.update(status='UNKNOWN_OUTPUT_ERROR',parse_error=str(e))
  except subprocess.TimeoutExpired as e:
   rawout=e.stdout or b''
   with rawpath.open('xb') as f:f.write(rawout)
   obj={'status':'UNKNOWN_TIME_CAP','stdout_sha256':sha(rawout),'stderr':(e.stderr or b'').decode(errors='replace')}
  obj.update(case_id=cid,seed=case['seed'],elapsed_seconds=time.monotonic()-t,stdin_sha256=sha(payload));save(f'{label}_{cid}_v2.json',obj);records[label]=obj
 maps=[]
 for r in records.values():
  if r.get('status')=='COMPLETE':maps_from(r['candidate'],maps)
 unique=sorted({tuple(m) for m in maps});refrow={'status':'UNKNOWN_NO_MAPS','case_id':cid,'seed':case['seed'],'candidate_map_count':len(unique)}
 if unique:
  refinput,meta=model_payload(lang,case['alphabet'],bodies,[list(x) for x in unique]);t=time.monotonic()
  with (OUT/f'refiner_{cid}_v2.stdin').open('xb') as f:f.write(refinput)
  try:
   proc=subprocess.run([str(REF)],input=refinput,capture_output=True,timeout=300,cwd=ROOT)
   with (OUT/f'refiner_{cid}_v2.stdout').open('xb') as f:f.write(proc.stdout)
   refrow={'status':'COMPLETE' if proc.returncode==0 else 'UNKNOWN_EXECUTION_ERROR','returncode':proc.returncode,'stderr':proc.stderr.decode(errors='replace')}
   if proc.returncode==0:
    try:refrow['result']=json.loads(proc.stdout);assert refrow['result'].get('status')=='COMPLETE'
    except (ValueError,AssertionError,AttributeError) as e:refrow.update(status='UNKNOWN_OUTPUT_ERROR',parse_error=str(e))
  except subprocess.TimeoutExpired as e:
   out=e.stdout or b''
   with (OUT/f'refiner_{cid}_v2.stdout').open('xb') as f:f.write(out)
   refrow={'status':'UNKNOWN_TIME_CAP','stdout_sha256':sha(out),'stderr':(e.stderr or b'').decode(errors='replace')}
  refrow.update(case_id=cid,seed=case['seed'],candidate_map_count=len(unique),elapsed_seconds=time.monotonic()-t,stdin_sha256=sha(refinput),word_model=meta)
 save(f'refiner_{cid}_v2.json',refrow);save(f'CASE_COMPLETION_{cid}_v2.json',{'status':'COMPLETE' if refrow['status']=='COMPLETE' and all(x['status']=='COMPLETE' for x in records.values()) else 'UNKNOWN','elapsed_seconds':time.monotonic()-t0,'representation_sha256':source_digest,'baseline':records['baseline']['status'],'soft':records['soft']['status'],'refiner':refrow['status']})
 print(json.dumps({'case_id':cid,'baseline':records['baseline']['status'],'soft':records['soft']['status'],'refiner':refrow['status']}))
def per_body_metrics(lang,alphabet,bodies,m):
 spec=importlib.util.spec_from_file_location('ctxmodelv2',OUT/'contextual_model_v2.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
 model,_=mod.load_context_model(lang.lower());freq=[m.count(c) for c in range(len(alphabet))];rows=[]
 for bi,body in enumerate(bodies):
  text=''.join(alphabet[m[q]] for q in body);last={};channel=0.0;legal=True
  for q in body:
   ch=m[q];den=freq[ch]-(1 if ch in last else 0)
   if den<=0 or last.get(ch)==q:legal=False;channel=-float('inf');break
   channel-=__import__('math').log(den);last[ch]=q
  rows.append({'body_index':bi,'decoded_text':text,'length':len(body),'raw_contextual_log_mass':model.score(text),'uniform_recency_log_probability':channel,'joint_objective':model.score(text)+channel if legal else -float('inf'),'physical_recency_legal':legal})
 return rows
def map_is_legal(m,bodies):
 for body in bodies:
  last={}
  for label in body:
   char=m[label]
   if last.get(char)==label:return False
   last[char]=label
 return True
def freeze_selection():
 s=getstarted();menu=json.loads(MENU.read_bytes());
 if (OUT/'EXECUTION_SELECT_v2.json').exists():raise RuntimeError('Selection execution marker already exists; preserve attempt and version separately.')
 save('EXECUTION_SELECT_v2.json',{'utc':datetime.now(timezone.utc).isoformat(),'status':'STARTED_AFTER_REVIEW_BEFORE_SAVED_INPUT_OPEN','protocol_sha256':sha((OUT/'STARTED_v2.json').read_bytes()),'representation_expected_sha256':s['expected_representation_sha256'],'seeds':[x['seed'] for x in menu['cases']],'review_record_sha256':s['review_record_sha256']});
 _,representation=load_rep(s); rows=[]
 for case in menu['cases']:
  cid=case['case_id'];r=json.loads((OUT/f'refiner_{cid}_v2.json').read_bytes());finals=r.get('result',{}).get('finalists',[])
  chosen=min(finals,key=lambda x:(-x['objective'],tuple(x['map']))) if finals else None
  rows.append({'case_id':cid,'status':'SELECTED' if chosen else 'UNKNOWN_NO_FINALIST','selected':chosen,'finalist_count':len(finals),'candidate_source_hashes':{x:sha((OUT/f'{x}_{cid}_v2.json').read_bytes()) for x in ('baseline','soft')},'refiner_sha256':sha((OUT/f'refiner_{cid}_v2.json').read_bytes())})
 save('SELECTION_v2.json',{'status':'FROZEN_BEFORE_INTERPRETATION' if all(x['status']=='SELECTED' for x in rows) else 'FROZEN_WITH_UNKNOWN_CASES','cases':rows,'objective':'raw contextual log boundary mass over eight reset bodies + uniform depth-one recency log probability','tie_break':'highest objective then lexicographically smallest map','truth_access':False,'representation_sha256':s['expected_representation_sha256']})
 # Decode all finalists and stable selections for audit; no truth/key comparison is performed.
 alph={c['case_id']:c['alphabet'] for c in menu['cases']};decoded=[]
 for row in rows:
  cid=row['case_id'];a=alph[cid];finals=json.loads((OUT/f'refiner_{cid}_v2.json').read_bytes()).get('result',{}).get('finalists',[])
  for ix,item in enumerate(finals):
   m=item['map'];bodies=[r[1] for r in representation['body_rows']];per=per_body_metrics(cid,a,bodies,m);legality=map_is_legal(m,bodies);rawsum=sum(x['raw_contextual_log_mass'] for x in per);chansum=sum(x['uniform_recency_log_probability'] for x in per);
   decoded.append({'case_id':cid,'rank':ix+1,'map':m,'body_names':[r[0] for r in representation['body_rows']],'decoded_bodies':[x['decoded_text'] for x in per],'body_lengths':[x['length'] for x in per],'per_body_metrics':per,'physical_recency_legal':legality,'raw_contextual_log_mass':item['raw_log_mass'],'python_per_body_raw_mass_sum':rawsum,'uniform_recency_log_probability':item['channel_log_probability'],'python_per_body_channel_sum':chansum,'joint_objective':item['objective'],'python_joint_sum':rawsum+chansum,'objective_audit_abs_error':abs((rawsum+chansum)-item['objective']),'stable_selected':row['selected'] is not None and item['map']==row['selected']['map']})
 save('FROZEN_FINALISTS_WITH_TEXT_v2.json',{'status':'FROZEN_MAPS_AND_DECODED_TEXTS_NO_TRUTH_COMPARISON','selection_sha256':sha((OUT/'SELECTION_v2.json').read_bytes()),'cases':decoded,'language_or_plaintext_inference':'not performed','physics':'Each map is explicitly checked against the per-body no-repeat-label-for-a-plaintext-character constraint; each body includes raw contextual mass, recency channel, and their sum.'})
 print(json.dumps({'status':'SELECTION_FROZEN','cases':[r['case_id']+':'+r['status'] for r in rows]}))
def main():
 mode=sys.argv[1]
 if mode=='start' and len(sys.argv)==3:start(sys.argv[2]);return
 if mode=='run' and len(sys.argv)==3:run_case(sys.argv[2]);return
 if mode=='select' and len(sys.argv)==2:freeze_selection();return
 raise SystemExit('usage: run_v2.py start REVIEW_ARTIFACT | run EN | run FI | select')
if __name__=='__main__':main()
