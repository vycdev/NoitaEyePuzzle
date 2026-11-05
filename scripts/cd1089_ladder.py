"""Frozen crib-conditioned fresh-plant ladder and separate owner gate."""
from cd1089_sources import *
from cd1089_solver import solve

def freeze():
 clock('stage2_freeze_before')
 kept=read(R/'REFUTATION1089.json')['kept']
 write(R/'LADDER_FREEZE1089.json',dict(before_ladder_plants=True,recipes=kept,shapes=SHAPES,cap_seconds=300,workers=2,threads_per_worker=1,source='Unchanged1085 joined-prose law with18copies,36openingforks,two5characterclass-preserving W1bridges;100000bridgeattempts; one source/key draw with no outcome resampling. Fresh independent seeds at every rung and gate. Four new books per rung; recipe cohorts use separate random windows/keys on those books.',book_slots=dict(development=0,long=1,middle=2,short=3,gate=4,decoy=5),pilot_seed=1089100000,gate_seed=1089200000,selected='First complete exact SAT witness from the pinned1086circuit plus hard crib constraints. No language score, source-copy equality or action history supplied. H27 bits remain free. Positive class counts are lower bounds only.',owner=read(R/'PINS1089.json')['owner_rule'],pilot='Four plants at each rung, longest first. Stop descending at first fewer than3ownerrecoveries; longest failure is CRIB_WALL. Lstar is shortest passed rung. Fresh4plant gate at Lstar with4strict1084nulls/wrongcrib and4strict1084nulls/true-shapedcrib. All8nulls must prove EMPTY; conservative sufficient unreadability rule.',seal='Inputs/answers separate files. Complete cohort outputs sealed before evaluator opens any answers. Same-executor procedural separation, no independent human or OS blinding claim.',stage2_deadline_awake_seconds=7200,stage3_deadline_awake_seconds=10800,deadline_rule='Do not begin any call after6900awake seconds: its300second cap must fit the7200second Stage2 deadline. Do not start a cohort after6780seconds. Unstarted work is TIME_LIMIT, never a cipher failure. Each recipe completes its descending ladder before its separate gate.'))
 checkpoint('freeze full crib ladder selection owner gate and source law before plants')

def prepare(name,rung,phase='pilot'):
 clock('stage2_prepare_before',recipe=name,rung=rung,phase=phase);f=read(R/'LADDER_FREEZE1089.json');ri=ADMITTED.index(name)
 books=sources(4 if phase=='gate'else 1+rung,phase if phase=='gate'else f'rung{rung}')
 shape=SHAPES[rung];cases=[];m=recipe(name)
 for i,b in enumerate(books):
  seed=(f['gate_seed']if phase=='gate'else f['pilot_seed']+rung*100000)+ri*1000+i
  full=G/f'answers/{name}_{phase}{rung}_{i}.json';ip=G/f'inputs/{name}_{phase}{rung}_{i}.json'
  try:
   x=plant(name,seed,b,full);crib=crib_of(x['plaintext'],shape);write(ip,dict(ciphertext=x['ciphertext'],crib=crib,recipe=m))
   row=dict(i=i,seed=seed,book=b['book'],input=pin(ip),answer=pin(full),source_pass=True)
   if phase=='gate':
    nulls=[]
    for kind in ['wrong','true']:
     child,cert=make_null(m,x['ciphertext'],seed+5000+(kind=='true')*10000,truth=None)
     cribnull=wrong_crib(x['plaintext'],shape,seed+7000)if kind=='wrong'else crib
     np_=G/f'inputs/{name}_gate{rung}_{i}_null_{kind}.json';cp=R/f'GATE_NULLCERT_{name}_{i}_{kind}1089.json'
     write(np_,dict(ciphertext=child,crib=cribnull,recipe=m));write(cp,cert);nulls.append(dict(kind=kind,input=pin(np_),certificate=pin(cp)))
    row['nulls']=nulls
   cases.append(row)
  except RuntimeError as e:cases.append(dict(i=i,seed=seed,book=b['book'],source_pass=False,error=str(e)))
 seal=R/f'{name}_{phase}{rung}_INPUT_SEAL1089.json';write(seal,dict(recipe=name,rung=rung,phase=phase,shape=shape,cases=cases,before_solving=True))
 return seal

def run(name,rung,phase):
 clock('stage2_solve_before',recipe=name,rung=rung,phase=phase);seal=read(R/f'{name}_{phase}{rung}_INPUT_SEAL1089.json');calls=[]
 for c in seal['cases']:
  if not c['source_pass']:continue
  items=[dict(kind='plant',input=c['input'])]+[dict(kind='null_'+n['kind'],input=n['input'])for n in c.get('nulls',[])]
  for q in items:
   if (dt.datetime.now(dt.timezone.utc)-START).total_seconds()>6900:
    calls.append(dict(i=c['i'],kind=q['kind'],not_run='Stage2 deadline cannot fit another300second call'));continue
   x=read(ROOT/q['input']['path']);o,call=solve(x['recipe'],x['ciphertext'],f'{name}_{phase}{rung}_{c["i"]}_{q["kind"]}',cap=300,crib=x['crib'])
   calls.append(dict(i=c['i'],kind=q['kind'],call=call))
 write(R/f'{name}_{phase}{rung}_OUTPUT_SEAL1089.json',dict(calls=calls,all_outputs_sealed_before_answer_reveal=True))
 clock('stage2_outputs_sealed',recipe=name,rung=rung,phase=phase,calls=len(calls))

def grade(name,rung,phase):
 clock('stage2_grade_before',recipe=name,rung=rung,phase=phase);inp=read(R/f'{name}_{phase}{rung}_INPUT_SEAL1089.json');out=read(R/f'{name}_{phase}{rung}_OUTPUT_SEAL1089.json');rows=[];nulls=[]
 for c in inp['cases']:
  if not c['source_pass']:rows.append(dict(i=c['i'],success=False,source_error=c['error']));continue
  entry=next(q for q in out['calls']if q['i']==c['i']and q['kind']=='plant')
  if 'call'not in entry:
   rows.append(dict(i=c['i'],success=False,not_run=entry['not_run']));continue
  call=entry['call'];o=read(ROOT/call['output']['path']);a=read(ROOT/c['answer']['path']);x=read(ROOT/c['input']['path']);w=o['witnesses'][0]if o['witnesses']else None
  correct=sum(p==q for r,s in zip(a['plaintext'],w['text'])for p,q in zip(r,s))if w else 0
  truth_valid=encode(x['recipe'],a['plaintext'],a['naming'],a['classmap'])==x['ciphertext'];valid=bool(w)and encode(x['recipe'],w['text'],w['naming'],w['classmap'])==x['ciphertext']
  residuals=[dict(body=b,offset=t,planted=p,selected=q)for b,(r,s)in enumerate(zip(a['plaintext'],w['text']))for t,(p,q)in enumerate(zip(r,s))if p!=q]if w else[]
  success=bool(valid and truth_valid and correct>=1007)
  rows.append(dict(i=c['i'],book=c['book'],success=success,correct=correct,total=1027,exact=correct==1027,status=o['status'],classes_emitted=len(o['witnesses']),all_classes=None,planted_reencrypts=truth_valid,selected_reencrypts=valid,equivalence_certified=valid and truth_valid,residuals=residuals if valid else[],call=call,anatomy={k:o[k]for k in ['nodes','conflicts','last_cp_status','trie_nodes','swap_variables','source_variables','crib_lengths','tightened_domain_histograms']}))
  for q in [q for q in out['calls']if q['i']==c['i']and q['kind']!='plant']:
   if 'call'not in q:
    nulls.append(dict(i=c['i'],kind=q['kind'],empty=False,not_run=q['not_run']));continue
   no=read(ROOT/q['call']['output']['path']);nulls.append(dict(i=c['i'],kind=q['kind'],empty=no['status']=='COMPLETE'and not no['witnesses'],unreadable_review='PENDING'if no['witnesses']else None,status=no['status'],legal=len(no['witnesses']),call=q['call']))
 successes=sum(r['success']for r in rows);passed=successes>=3 and(phase!='gate'or len(nulls)==8 and all(n['empty']for n in nulls))
 result=dict(recipe=name,rung=rung,shape=inp['shape'],phase=phase,successes=successes,passed=passed,rows=rows,nulls=nulls,eye_authorized=phase=='gate'and passed,null_readability_review_pending=any(n.get('unreadable_review')=='PENDING'for n in nulls))
 write(R/f'{name}_{phase}{rung}_GRADE1089.json',result);clock('stage2_cohort_checkpoint',recipe=name,rung=rung,phase=phase,successes=successes,passed=passed)
 return result

if __name__=='__main__':
 action=sys.argv[1]
 if action=='freeze':freeze()
 else:globals()[action](sys.argv[2],int(sys.argv[3]),sys.argv[4])
