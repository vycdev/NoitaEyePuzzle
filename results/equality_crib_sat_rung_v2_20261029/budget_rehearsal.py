"""Repeat the complete production route with final per-arm caps; preserve the original rehearsal."""
from controls import *
CAPS={'C0/plant': 60, 'C0/null': 30, 'C1/plant': 180, 'C1/null': 15, 'C2/plant': 60, 'C2/null': 15}

def budget_rehearsal():
 from pipeline import execute_cohort,finalize
 import copy
 clock('stage1 full production rehearsal before')
 rows,receipt=execute_cohort('budget_rehearsal',range(332001000,332001002),8,3,8,seconds=CAPS)
 seal=json.loads((H/'BUDGET_REHEARSAL_SEAL.json').read_text())
 base,k,_,_=make(8,3,8,332001000);p=packet(base,k,'LF4','C2',base)
 supplied=solve(p,20,256,{'key':k,'words':base['words']});assert supplied['count_exact'] and supplied['classes_found']==1
 for w in supplied['witnesses']:validate(p,w)
 conflict={**p,'equalities':p['equalities']+[[0,0,1,0,1]],'known':[[0,0,0],[1,0,1]]}
 unsat=solve(conflict,20);assert unsat['status']=='EXHAUSTED' and unsat['classes_found']==0
 capped=solve(p,.000001);assert capped['status']=='TIME_CAPPED'
 countcap=solve(p,20,1,{'key':k,'words':base['words']});assert countcap['status']=='COUNT_CAPPED' and countcap['classes_found']==1
 rejects=[]
 def rejected(label,operation):
  try:operation()
  except (AssertionError,ValueError,KeyError,TypeError,IndexError):rejects.append(label);return
  raise AssertionError('corruption accepted '+label)
 for label,mutate in [('hash',lambda x:x.update(output_hash={'sha256':'bad','bytes':0})),('semantic',None),('count',None),('seed',lambda x:x.update(seed=x['seed']+1))]:
  bad=copy.deepcopy(seal)
  if mutate:mutate(bad['rows'][0])
  else:
   e=bad['rows'][0];o=json.loads((G/e['output']).read_text());e['output']='bad_budget_'+label+'.json'
   if label=='semantic':o['witnesses'][0]['key']['deck']=[0]*8
   else:o['classes_found']+=1
   dump(G/e['output'],o);e['output_hash']=digest(G/e['output'])
  path=G/('corrupt_budget_'+label+'_seal.json');dump(path,bad);rejected(label,lambda path=path:grade(json.loads(path.read_text())))
 expected=[(r['seed'],r['mode'],r['level'],r['kind']) for r in rows]
 rejected('missing-finalizer',lambda:finalize('budget_rehearsal',seal,rows[:-1],expected))
 rejected('duplicate-finalizer',lambda:finalize('budget_rehearsal',seal,rows+[rows[0]],expected))
 assert len(rows)==24 and receipt['complete']
 # Report writer reproducibility through the production finalizer a second time.
 table=digest(H/'BUDGET_REHEARSAL_TABLE.md');receipt2=finalize('budget_rehearsal',seal,rows,expected);assert table==receipt2['table']
 result={'complete':True,'pairs':2,'outputs':len(rows),'seed_replays':len(rows),'witnesses':sum(r['classes_found'] for r in rows),'physical_ticks':receipt['physical_ticks'],'actual_null_branches':sum(r['kind']=='null' for r in rows),'supplied_exact':True,'UNSAT_branch':True,'real_timeout':True,'count_cap_branch':True,'corruptions_rejected':rejects,'finalizer_and_report_rebuilt':True,'entry_point':'pipeline.execute_cohort (same as main)','receipt':digest(H/'BUDGET_REHEARSAL_FINALIZED.json'),'seconds_per_class':[{'mode':r['mode'],'kind':r['kind'],'level':r['level'],'seconds_per_class':r['seconds_per_class'],'query_seconds_per_class':r['query_seconds_per_class']} for r in rows]}
 dump(H/'BUDGET_REHEARSAL.json',result);clock('stage1 rehearsal checkpoint')


if __name__=='__main__':
 try:
  budget_rehearsal()
 except BaseException as e:
  dump(H/'BUDGET_INVALID.json',{'stage':'budget_rehearsal','error':repr(e),'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()});raise
