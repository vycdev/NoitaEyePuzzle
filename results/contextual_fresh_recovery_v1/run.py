"""Fixed-seed fresh contextual-lexical search; truth is never opened here."""
from datetime import datetime,timezone
import hashlib,importlib.util,json,math,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
CTX=ROOT/'results/context_search_trial_v1';REC=ROOT/'results/recency_language_trial_v1'
BASE=REC/'baseline.exe';SOFT=ROOT/'results/soft_recency_search_attempt02/soft_recency_anneal.exe'
REFINER=ROOT/'results/contextual_lexical_trial_v1/contextual_refiner.exe'
WEIGHTS={'EN':REC/'case_01.weights.txt','FI':REC/'case_02.weights.txt'}
ORDER=['EN_675','EN_875','FI_675','FI_875'];SEEDS=[2026100831,2026100832,2026100833,2026100834]
def sha(b):return hashlib.sha256(b).hexdigest()
def save(name,obj):
 with (OUT/name).open('x',encoding='utf-8',newline='\n') as f:json.dump(obj,f,ensure_ascii=False,indent=2,allow_nan=False);f.write('\n')
def pins_ok(started):
 for p in started['pins']:assert sha((ROOT/p['path']).read_bytes())==p['sha256'],p['path']
def gather_maps(obj,out):
 if isinstance(obj,dict):
  m=obj.get('map')
  if isinstance(m,list) and len(m)==83 and all(type(x)==int for x in m):out.append(m)
  for v in obj.values():gather_maps(v,out)
 elif isinstance(obj,list):
  for v in obj:gather_maps(v,out)
def contextual_payload(case,maps):
 lang='en' if case['case_id'].startswith('EN') else 'fi';alphabet=case['alphabet'];ids={c:i for i,c in enumerate(alphabet)}
 spec=importlib.util.spec_from_file_location('contextual_model',OUT/'contextual_model.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
 model_obj=mod.load_json(CTX/f'{lang}.ngram.json.gz');old=json.loads((ROOT/f'results/lexical_selection_diagnostic_v1/{lang}_token_probabilities.json').read_bytes())
 wb=mod.wb_class()(model_obj);words,meta=mod.recover_word_distribution(old,wb,alphabet)
 rows=model_obj['counts'];lines=[f'{len(alphabet)} {len(rows)}']
 for row in rows:
  t=row['tokens'];lines.append(str(len(t))+' '+' '.join(map(str,t))+' '+str(row['count']))
 lines.append(str(len(words)))
 for w,q in words.items():lines.append(str(len(w))+' '+' '.join(str(ids[c]) for c in w)+' '+format(q,'.17g'))
 lines.append(str(len(case['ciphertext_bodies'])))
 for body in case['ciphertext_bodies']:lines.append(str(len(body))+' '+' '.join(map(str,body)))
 lines.append(str(len(maps)))
 for m in maps:lines.append(' '.join(map(str,m)))
 return ('\n'.join(lines)+'\n').encode('ascii'),meta
def main():
 mode=sys.argv[1];started=json.loads((OUT/'STARTED.json').read_bytes());pins_ok(started)
 if mode=='run':
  cid=sys.argv[2];case=next(c for c in json.loads((OUT/'SOLVER_INPUT.json').read_bytes())['cases'] if c['case_id']==cid)
  ordinal=ORDER.index(cid);lang=cid[:2];A=len(case['alphabet']);bodies=case['ciphertext_bodies']
  weights=WEIGHTS[lang].read_text(encoding='ascii')
  payload=(f'HOMOPHONIC_ANNEAL_V1\n{A}\n{SEEDS[ordinal]} 12 200000\n20 0.05 0.2\n'+weights+'8 0\n'+''.join(str(len(b))+' '+' '.join(map(str,b))+'\n' for b in bodies)).encode('ascii')
  if not (OUT/f'EXECUTION_{cid}.json').exists():save(f'EXECUTION_{cid}.json',{'utc':datetime.now(timezone.utc).isoformat(),'case_id':cid,'seed':SEEDS[ordinal],
   'fixture_sha256':sha((OUT/'SOLVER_INPUT.json').read_bytes()),'native_stdin_sha256':sha(payload),'proposal_budget':{'restarts':12,'proposals_per_restart':200000}})
  records={};begin=time.monotonic()
  for method,exe in [('baseline',BASE),('soft',SOFT)]:
   t=time.monotonic();r={}
   try:
    proc=subprocess.run([str(exe)],input=payload,capture_output=True,timeout=60,cwd=ROOT)
    rawpath=OUT/f'{method}_{cid}.stdout'
    with rawpath.open('xb') as f:f.write(proc.stdout)
    r={'status':'UNKNOWN_EXECUTION_ERROR' if proc.returncode else 'COMPLETE','returncode':proc.returncode,
       'stderr':proc.stderr.decode(errors='replace'),'stdout_sha256':sha(proc.stdout)}
    if proc.returncode==0:
     try:
      candidate=json.loads(proc.stdout);assert candidate.get('seed')==SEEDS[ordinal];assert candidate.get('restarts')==12
      assert candidate.get('proposals_per_restart')==200000
      assert len(candidate.get('restart_results',[]))==12
      r['candidate']=candidate
     except (ValueError,AssertionError,TypeError,AttributeError) as e:r.update(status='UNKNOWN_OUTPUT_ERROR',parse_error=str(e))
   except subprocess.TimeoutExpired as e:
    raw=e.stdout or b'';rawpath=OUT/f'{method}_{cid}.stdout'
    with rawpath.open('xb') as f:f.write(raw)
    r={'status':'UNKNOWN_TIME_CAP','stdout_sha256':sha(raw),'stderr':(e.stderr or b'').decode(errors='replace')}
   r.update(method=method,case_id=cid,seed=SEEDS[ordinal],elapsed_seconds=time.monotonic()-t,stdin_sha256=sha(payload))
   save(f'{method}_{cid}.json',r);records[method]=r
  maps=[]
  for r in records.values():
   if r.get('status')=='COMPLETE':gather_maps(r['candidate'],maps)
  maps=list(sorted({tuple(m) for m in maps}))
  refrec={'status':'UNKNOWN_NO_MAPS','case_id':cid,'seed':SEEDS[ordinal],'candidate_map_count':len(maps)}
  if maps:
   refinput,meta=contextual_payload(case,maps);path=OUT/f'refiner_{cid}.stdin'
   with path.open('xb') as f:f.write(refinput)
   t=time.monotonic()
   try:
    p=subprocess.run([str(REFINER)],input=refinput,capture_output=True,timeout=300,cwd=ROOT)
    refrec={'status':'COMPLETE' if p.returncode==0 else 'UNKNOWN_EXECUTION_ERROR','returncode':p.returncode,'stderr':p.stderr.decode(errors='replace')}
    with (OUT/f'refiner_{cid}.stdout').open('xb') as f:f.write(p.stdout)
    if p.returncode==0:
     try:refrec['result']=json.loads(p.stdout);assert refrec['result']['status']=='COMPLETE'
     except (ValueError,KeyError,AssertionError) as e:refrec.update(status='UNKNOWN_OUTPUT_ERROR',parse_error=str(e))
   except subprocess.TimeoutExpired as e:
    raw=e.stdout or b''
    with (OUT/f'refiner_{cid}.stdout').open('xb') as f:f.write(raw)
    refrec={'status':'UNKNOWN_TIME_CAP','stdout_sha256':sha(raw),'stderr':(e.stderr or b'').decode(errors='replace')}
   refrec.update(case_id=cid,seed=SEEDS[ordinal],candidate_map_count=len(maps),elapsed_seconds=time.monotonic()-t,
                 stdin_sha256=sha(refinput),word_model=meta)
  save(f'refiner_{cid}.json',refrec)
  save(f'CASE_COMPLETION_{cid}.json',{'status':'COMPLETE' if refrec['status']=='COMPLETE' and all(x.get('status')=='COMPLETE' for x in records.values()) else 'UNKNOWN',
       'elapsed_seconds':time.monotonic()-begin,'baseline':records['baseline']['status'],'soft':records['soft']['status'],'refiner':refrec['status']})
  print(json.dumps({'case_id':cid,'baseline':records['baseline']['status'],'soft':records['soft']['status'],'refiner':refrec['status'],'elapsed_seconds':time.monotonic()-begin}));return
 if mode=='select':
  rows=[]
  for cid in ORDER:
   ref=json.loads((OUT/f'refiner_{cid}.json').read_bytes());b=json.loads((OUT/f'baseline_{cid}.json').read_bytes());s=json.loads((OUT/f'soft_{cid}.json').read_bytes())
   valid=ref.get('status')=='COMPLETE' and ref.get('result',{}).get('finalists')
   finals=ref['result']['finalists'] if valid else []
   chosen=min(finals,key=lambda x:(-x['objective'],tuple(x['map']))) if finals else None
   rows.append({'case_id':cid,'status':'SELECTED' if chosen else 'UNKNOWN_NO_FINALIST',
    'selected_map':None if chosen is None else chosen['map'],'selected_objective':None if chosen is None else chosen['objective'],
    'finalist_count':len(finals),'baseline_status':b['status'],'soft_status':s['status'],'refiner_status':ref['status'],
    'baseline_record_sha256':sha((OUT/f'baseline_{cid}.json').read_bytes()),'soft_record_sha256':sha((OUT/f'soft_{cid}.json').read_bytes()),
    'refiner_record_sha256':sha((OUT/f'refiner_{cid}.json').read_bytes()),'seed':SEEDS[ORDER.index(cid)]})
  status='FROZEN_BEFORE_TRUTH_ACCESS' if all(r['status']=='SELECTED' for r in rows) else 'FROZEN_WITH_UNKNOWN_CASES'
  save('SELECTION.json',{'status':status,'cases':rows,'source_pins':started['pins'],'truth_access':False,
   'tie_break':'highest objective then lexicographically smallest integer map','objective':'raw contextual log boundary mass over eight reset bodies + uniform depth-one recency log probability, coefficient 1',
   'normalization_note':'Raw D[n] used; contextual-design erratum confirms old renewal Z_n is valid, omitted as fixed-length candidate-independent constant.'})
  print(json.dumps({'status':status,'cases':[{'case_id':r['case_id'],'selected':r['status'],'objective':r['selected_objective']} for r in rows]}));return
 raise SystemExit('usage: run.py run CASE_ID | select')
if __name__=='__main__':main()
