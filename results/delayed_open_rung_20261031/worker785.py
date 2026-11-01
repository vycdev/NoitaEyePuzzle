print('785_SAMPLER_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,time,signal
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sampler785 import *
tag=int(sys.argv[1]);mode=sys.argv[2];budget=float(sys.argv[3]);seed=int(sys.argv[4]);stem=sys.argv[5];oracle=sys.argv[6] if len(sys.argv)>6 else ''
if mode!='census':signal.signal(signal.SIGPROF,signal.SIG_DFL);signal.setitimer(signal.ITIMER_PROF,max(.001,budget-time.process_time()))
pk=packet(tag);p=pk['params'];ct=pk['ciphertext'];r=random.Random(seed);start=time.process_time();evals=rawdraws=full=positive=nodes=caps=0;unique={};classes=[];binding_rows=[];pcache={};supplied=read(oracle)['key'] if oracle else None
def guard(event,args):
 if event=='open' and isinstance(args[0],(str,bytes)):
  name=str(args[0])
  if any(s in name for s in ['finnish_language_fixture_private','evaluator','model518.py','scratch/']):raise PermissionError('input-only search guard: '+name)
sys.addaudithook(guard)
def snap(final=False):
 x=dict(tag=tag,mode=mode,seed=seed,budget=budget,cpu=time.process_time(),search_cpu=time.process_time()-start,evaluations=evals,raw_draws=rawdraws,conditioning='unconditional: every R/I key has fixed cyclic S crossing B; no rejection needed',full_depth=full,source_positive=positive,unique_classes=len(unique),class_ids=sorted(unique),classes=classes,nodes=nodes,capped_values=caps,binding_census=binding_rows)
 save(f'generated/solver/{stem}.{"output" if final else "progress"}.json',x);return x
snap()
while (evals<int(budget) if mode=='census' else time.process_time()<budget):
 k={**supplied,'deck':list(range(p['n']))} if supplied else draw(p,r);rawdraws+=1;evals+=1;x=dl(k,ct);full+=x['DL']==sum(p['lengths']);nodes+=x['nodes'];caps+=x['capped'];hit=None
 if x['completions']:
  seq=x['completions'][0]['text'];code=tuple(canon(seq))
  if code not in pcache:pcache[code]=tree(split(seq,p['lengths']))==p['prefix'] and probability(p,split(seq,p['lengths']))>0
  if pcache[code]:
   hit=accepted(p,k,ct,x);positive+=1;unique[hit['class_id']]=hit
   if mode!='census':hit.update(found_cpu=time.process_time(),found_evaluation=evals);classes=[hit];snap(True);break
 if mode=='census' and evals<=32:
  y=dl(k,ct,all_bindings=True);positive_ids=set()
  for comp in y['completions']:
   seq=comp['text'];code=tuple(canon(seq))
   if code not in pcache:pcache[code]=tree(split(seq,p['lengths']))==p['prefix'] and probability(p,split(seq,p['lengths']))>0
   if pcache[code]:
    kk=witness(k,comp);tt=split(seq,p['lengths']);assert legal(kk,p) and encode(kk,tt)==ct and positions(kk,tt)==ct;positive_ids.add(objsha(canon(seq)))
  binding_rows.append(dict(draw=evals,all_bindings_observed=y['bindings'],source_classes=len(positive_ids),first_positive=bool(hit),capped=y['capped'],node_cap=20000,nodes=y['nodes']))
 if evals%1000==0:snap();print('785_SAMPLER',tag,mode,evals,full,positive,round(time.process_time(),2),flush=True)
if mode=='census':classes=list(unique.values())
snap(True)
