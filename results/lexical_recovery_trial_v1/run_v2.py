"""Run the frozen fresh lexical recovery calibration, keeping truth out of selection."""
from datetime import datetime,timezone
import hashlib,json,math,os,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];TRIAL=Path(__file__).resolve().parent;OUT=TRIAL/'attempt02';OUT.mkdir(exist_ok=True)
FROZEN=ROOT/'results/lexical_selection_diagnostic_v1'; REC=ROOT/'results/recency_language_trial_v1'
BASE=REC/'baseline.exe'; SOFT=ROOT/'results/soft_recency_search_attempt02/soft_recency_anneal.exe'
WEIGHTS={'EN':REC/'case_01.weights.txt','FI':REC/'case_02.weights.txt'}
SEEDS=[2026100811,2026100812,2026100813,2026100814]
def sha(b):return hashlib.sha256(b).hexdigest()
def save(name,obj):
 with (OUT/name).open('x',encoding='utf-8',newline='\n') as f:json.dump(obj,f,ensure_ascii=False,indent=2,allow_nan=False);f.write('\n')
def pin(p):return {'path':str(p.relative_to(ROOT)).replace('\\','/'),'sha256':sha(p.read_bytes())}
def gather_maps(obj,out):
 if isinstance(obj,dict):
  v=obj.get('map')
  if isinstance(v,list) and len(v)==83 and all(type(x)==int for x in v):out.append(v)
  for x in obj.values():gather_maps(x,out)
 elif isinstance(obj,list):
  for x in obj:gather_maps(x,out)
def main():
 mode=sys.argv[1]
 if mode=='initialize':
  paths=[Path(__file__),TRIAL/'prepare.py',TRIAL/'native_controls.py',TRIAL/'lexical_refine.cpp',TRIAL/'native_lexical_score.cpp',TRIAL/'native_lexical_score.exe',TRIAL/'SOLVER_INPUT.json',TRIAL/'PREPARE_RESULT.json',FROZEN/'run.py',FROZEN/'en_token_probabilities.json',FROZEN/'fi_token_probabilities.json',ROOT/'scripts/homophonic_anneal.cpp',BASE,ROOT/'results/soft_recency_search_attempt02/soft_recency_anneal.cpp',SOFT,WEIGHTS['EN'],WEIGHTS['FI']]
  pins=[pin(p) for p in paths]
  env=os.environ.copy();env.update(TMP=str(OUT),TEMP=str(OUT),TMPDIR=str(OUT))
  cp=subprocess.run(['clang++','-std=c++17','-O2',str(TRIAL/'lexical_refine.cpp'),'-o',str(OUT/'lexical_refine.exe')],capture_output=True,text=True,timeout=90,env=env,cwd=OUT)
  assert cp.returncode==0,cp.stderr
  pins += [pin(OUT/'lexical_refine.exe')]
  save('STARTED.json',{'utc':datetime.now(timezone.utc).isoformat(),'pins':pins,'case_order':['EN_065','EN_085','FI_065','FI_085'],
    'seeds':SEEDS,'baseline_soft_menu':{'restarts':12,'proposals_per_restart':200000,'per_process_cap_seconds':60},
    'lexical_refinement':{'top_unique_legal_maps':4,'greedy_best_improving_moves':10,'moves':'all legal single-label reassignments and all legal two-label swaps','objective':'sum over bodies of exact normalized lexical log likelihood plus uniform depth-one recency channel log probability (coefficient 1)','process_cap_seconds_per_case':300},
    'selection':'Score all legal native restart maps; choose top4 unique by objective; refine each; highest legal final objective wins, ties lexicographic. Freeze all cases before truth access.',
    'truth_access':False,'scope':'Fresh synthetic Kalevala controls only. No Eye/private/raw/ninth/scratch data.'})
  print(json.dumps({'status':'READY','native_refiner_sha256':sha((OUT/'lexical_refine.exe').read_bytes())}));return
 started=json.loads((OUT/'STARTED.json').read_bytes())
 for row in started['pins']:assert sha((ROOT/row['path']).read_bytes())==row['sha256'],row['path']
 if mode=='run':
  cid=sys.argv[2]; case=next(c for c in json.loads((TRIAL/'SOLVER_INPUT.json').read_bytes())['cases'] if c['case_id']==cid)
  ord=started['case_order'].index(cid); lang=cid[:2]; A=len(case['alphabet']);bodies=case['ciphertext_bodies'];weight=WEIGHTS[lang].read_text(encoding='ascii')
  payload=(f'HOMOPHONIC_ANNEAL_V1\n{A}\n{SEEDS[ord]} 12 200000\n20 0.05 0.2\n'+weight+'8 0\n'+''.join(str(len(b))+' '+' '.join(map(str,b))+'\n' for b in bodies)).encode('ascii')
  save('EXECUTION_'+cid+'.json',{'utc':datetime.now(timezone.utc).isoformat(),'case_id':cid,'seed':SEEDS[ord],
       'fixture_sha256':sha((TRIAL/'SOLVER_INPUT.json').read_bytes()),'stdin_sha256':sha(payload)})
  started_at=time.monotonic(); results={}
  for name,exe in [('baseline',BASE),('soft',SOFT)]:
   t=time.monotonic()
   try:
    p=subprocess.run([str(exe)],input=payload,capture_output=True,timeout=60,cwd=ROOT)
    r={'status':'COMPLETE' if p.returncode==0 else 'UNKNOWN_EXECUTION_ERROR','returncode':p.returncode,'stderr':p.stderr.decode(errors='replace')}
    if p.returncode==0:
     try:r['candidate']=json.loads(p.stdout);assert len(r['candidate'].get('restart_results',[]))==12
     except Exception as e:r.update(status='UNKNOWN_OUTPUT_ERROR',parse_error=str(e))
    else:r['stdout']=p.stdout.decode(errors='replace')
   except subprocess.TimeoutExpired as e:r={'status':'UNKNOWN_TIME_CAP','stdout':(e.stdout or b'').decode(errors='replace'),'stderr':(e.stderr or b'').decode(errors='replace')}
   r.update(method=name,case_id=cid,seed=SEEDS[ord],elapsed_seconds=time.monotonic()-t,stdin_sha256=sha(payload))
   save(f'{name}_{cid}.json',r);results[name]=r
  if all(x['status']=='COMPLETE' for x in results.values()):
   maps=[]
   for r in results.values():gather_maps(r['candidate'],maps)
   # deduplicate before sending to native objective/refinement program
   maps=list({tuple(m) for m in maps})
   model=json.loads((FROZEN/('en_token_probabilities.json' if lang=='EN' else 'fi_token_probabilities.json')).read_bytes())
   ids={c:i for i,c in enumerate(case['alphabet'])}; tokens=[(tok,[ids[c] for c in tok],math.log(p)) for tok,p in model.items()]
   lines=[f'{A} {len(tokens)}']
   for _,seq,lp in tokens:lines.append(str(len(seq))+' '+' '.join(map(str,seq))+' '+format(lp,'.17g'))
   lines.append(str(len(bodies)))
   for b in bodies:lines.append(str(len(b))+' '+' '.join(map(str,b)))
   lines.append(str(len(maps)))
   for m in maps:lines.append(' '.join(map(str,m)))
   refiner_input=('\n'.join(lines)+'\n').encode('ascii');refine_start=time.monotonic()
   try:
    p=subprocess.run([str(OUT/'lexical_refine.exe')],input=refiner_input,capture_output=True,timeout=300,cwd=ROOT)
    rr={'status':'COMPLETE' if p.returncode==0 else 'UNKNOWN_EXECUTION_ERROR','returncode':p.returncode,'stderr':p.stderr.decode(errors='replace')}
    if p.returncode==0:
     try:rr['result']=json.loads(p.stdout)
     except Exception as e:rr.update(status='UNKNOWN_OUTPUT_ERROR',parse_error=str(e),stdout=p.stdout.decode(errors='replace'))
    else:rr['stdout']=p.stdout.decode(errors='replace')
   except subprocess.TimeoutExpired as e:rr={'status':'UNKNOWN_TIME_CAP','stdout':(e.stdout or b'').decode(errors='replace'),'stderr':(e.stderr or b'').decode(errors='replace')}
   rr.update(case_id=cid,seed=SEEDS[ord],elapsed_seconds=time.monotonic()-refine_start,stdin_sha256=sha(refiner_input))
   save('lexical_'+cid+'.json',rr)
   # Keep the native objective finals as the sole frozen per-case candidates.
  save('CASE_EXECUTION_'+cid+'.json',{'status':'COMPLETE' if all(x['status']=='COMPLETE' for x in results.values()) else 'UNKNOWN','elapsed_seconds':time.monotonic()-started_at})
  print(json.dumps({'case_id':cid,'baseline':results['baseline']['status'],'soft':results['soft']['status'],'elapsed_seconds':time.monotonic()-started_at}));return
 if mode=='select':
  cases=[]
  for cid in started['case_order']:
   lex=json.loads((OUT/f'lexical_{cid}.json').read_bytes());assert lex['status']=='COMPLETE' and lex['result']['status']=='COMPLETE'
   finals=lex['result']['finalists'];assert finals
   chosen=sorted(finals,key=lambda x:(-x['score'],x['map']))[0]
   cases.append({'case_id':cid,'selected_map':chosen['map'],'selected_objective':chosen['score'],'finalist_count':len(finals),
     'lexical_record_sha256':sha((OUT/f'lexical_{cid}.json').read_bytes()),
     'baseline_record_sha256':sha((OUT/f'baseline_{cid}.json').read_bytes()),'soft_record_sha256':sha((OUT/f'soft_{cid}.json').read_bytes())})
  save('SELECTION.json',{'status':'FROZEN_BEFORE_TRUTH_ACCESS','cases':cases,'truth_access':False,'selection_tie_break':'lexicographically smallest integer map among equal objectives',
       'source_pins':started['pins']})
  print(json.dumps({'status':'FROZEN','cases':[{'case_id':c['case_id'],'score':c['selected_objective']} for c in cases]}));return
 raise SystemExit('usage: run.py initialize | run CASE_ID | select')
if __name__=='__main__':main()
