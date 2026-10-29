"""Exact brute-force correspondence and full disk-route rehearsals."""
from experiment import *

def brute(p):
 n=p['n'];A=len(p['reads']);lists=[enc.actions(n,p['reads'],a) for a in range(A)];sets=[set() for _ in LEVELS];tested=0
 # This is independent of CNF and uses the physical inverse, not known words.
 for deck in itertools.permutations(range(n)):
  for acts in itertools.product(*lists):
   key={'deck':list(deck),'actions':list(acts)};w=decode(p,key);tested+=1
   if w is None:continue
   sig=signature(p,key,w);sets[0].add(sig)
   if all(w[b][i:i+L]==w[d][j:j+L] for b,i,d,j,L in cribmap(len(p['cipher'][0]))):
    sets[1].add(sig)
    if all(w[0][t]==a for t,a in enumerate(p['prefix'])):sets[2].add(sig)
 return sets,tested

def correspondence():
 clock('stage1 correspondence before');rows=[]
 for mode in MODES:
  for index,(n,l) in enumerate([(4,4),(4,6),(5,6),(5,8),(6,8),(6,10)]):
   seed=322002000+index;base,k,_,_=make(n,2,l,seed);p=packet(base,k,mode,'C0',base);p['prefix']=base['words'][0][:4];t=time.monotonic();truth,tested=brute(p);elapsed=time.monotonic()-t
   for lev,expected in zip(LEVELS,truth):
    p=packet(base,k,mode,lev,base);o=solve(p,120,max(10000,len(expected)+1));assert o['count_exact'],(mode,n,l,lev,o['status'],len(expected));actual=set()
    for w in o['witnesses']:validate(p,w);actual.add(signature(p,w['key'],w['words']))
    assert actual==expected,(mode,n,l,lev,len(actual),len(expected),len(actual-expected),len(expected-actual))
    rows.append({'mode':mode,'n':n,'A':2,'l':l,'level':lev,'brute_keys':tested,'brute_s':elapsed,'exact_count':len(actual),'renaming_count':len(set(rename_signature(s) for s in actual)),'mismatches':0,'solver_s':o['whole_s']})
   clock(f'stage1 correspondence checkpoint {mode} N{n} l{l}');dump(H/'CORRESPONDENCE.json',{'rows':rows,'complete':len(rows)==36})
 return rows

def rehearsal():
 clock('stage1 rehearsal before');seal=run('rehearsal',range(322001000,322001002),8,3,8,seconds=30);rows=grade(json.loads((H/'REHEARSAL_SEAL.json').read_text()));summary=write_report(rows,H/'REHEARSAL_TABLE.md');dump(H/'REHEARSAL_GRADE.json',{'summary':summary,'rows':rows})
 # Explicit exhausted SAT and UNSAT routes, genuine timeout, corrupt-output rejection.
 base,k,nb,nk=make(8,3,8,322001000);p=packet(base,k,'LF4','C2',base)
 supplied=solve(p,20,32,{'key':k,'words':base['words']});assert supplied['count_exact'] and supplied['classes_found']==1
 for w in supplied['witnesses']:validate(p,w)
 conflict={**p,'equalities':p['equalities']+[[0,0,1,0,1]],'known':[[0,0,0],[1,0,1]]};unsat=solve(conflict,20);assert unsat['status']=='EXHAUSTED' and unsat['classes_found']==0
 capped=solve(p,.000001);assert capped['status']=='TIME_CAPPED'
 rejects=[]
 def rejected(label,operation):
  try:operation()
  except (AssertionError,ValueError,KeyError,TypeError,IndexError):rejects.append(label);return
  raise AssertionError('corruption accepted '+label)
 # All report/grade corruption checks saved/reloaded using production grader.
 import copy
 for label,mutate in [('hash',lambda x:x.update(output_hash={'sha256':'bad','bytes':0})),('semantic',None),('count',None),('seed',lambda x:x.update(seed=x['seed']+1))]:
  bad=copy.deepcopy(seal)
  if mutate:mutate(bad['rows'][0])
  else:
   e=bad['rows'][0];o=json.loads((G/e['output']).read_text());e['output']='bad_'+label+'.json'
   if label=='semantic':o['witnesses'][0]['key']['deck']=[0]*8
   else:o['classes_found']+=1
   dump(G/e['output'],o);e['output_hash']=digest(G/e['output'])
  path=G/('corrupt_'+label+'_seal.json');dump(path,bad);rejected(label,lambda path=path:grade(json.loads(path.read_text())))
 # Full-length 144 tick supplied-key/word control for all history lengths and fallback.
 controls=[]
 for mode in MODES:
  base,k,_,_=make(12,4,48,322001010);p=packet(base,k,mode,'C1',base);o=solve(p,30,32,{'key':k,'words':base['words']});assert o['count_exact'] and o['classes_found']==1
  phys=validate(p,o['witnesses'][0]);assert phys['guard_activations']>0;controls.append({'mode':mode,**phys,'solve_s':o['whole_s']})
 result={'complete':True,'pairs':2,'outputs':len(rows),'seed_replays':len(rows),'physical_ticks':summary['physical_ticks'],'actual_null_branches':12,'supplied_exact':True,'UNSAT_branch':True,'real_timeout':True,'corruptions_rejected':rejects,'full_shape_controls':controls,'summary':summary}
 dump(H/'REHEARSAL.json',result);clock('stage1 rehearsal checkpoint')

if __name__=='__main__':
 try:
  correspondence();rehearsal();clock('stage1 complete checkpoint')
 except BaseException as e:
  dump(H/'INVALID.json',{'stage':'stage1','error':repr(e),'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()});raise
