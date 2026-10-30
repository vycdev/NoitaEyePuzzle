#!/usr/bin/env python3
import copy, json, math, sys
from pathlib import Path
import experiment as e
R=Path(__file__).resolve().parent

def validate(item):
 f=item['fixture'];n=f['n'];a=f['a'];ds=e.domain(n,a);key=f['key']
 assert sorted(key['D'])==list(range(n)) and all(key['U'][x] in ds[x] for x in range(a))
 for variant,words,c in [('plant',f['words'],f['c']),('replacement',f['replacement_words'],f['replacement'])]:
  assert e.encrypt(n,a,f['lf'],key,words)[0]==c
  q=item[variant]
  if q['status']!='EXHAUSTED':continue
  assert q['keys_visited']==math.factorial(n)*math.prod(map(len,ds))
  assert sum(q['classes0'].values())==q['C0'] and sum(q['classesE'].values())==q['CE']
  assert q['CEI']==(q['CE'] if e.observed(c,f['edges'])[0] else 0)
  assert q['wrong_sigma_CEI']==0 and not e.observed(c,f['edges'],q['wrong_sigma'])[0]
  if q['CE']:
   raw=q['witness'].split(':');D=list(map(int,raw[0]));u=[list(map(int,s)) for s in raw[1].split('/') if s]
   witness={'D':D,'U':u};assert sorted(D)==list(range(n)) and all(u[x] in ds[x] for x in range(a))
   p=[list(map(int,s)) for s in q['witnessclass'].split('/') if s]
   assert e.encrypt(n,a,f['lf'],witness,p)[0]==c
   assert all(p[b][i+t]==p[d][j+t] for b,i,d,j,l in f['edges'] for t in range(l))
   assert q['witnessclass'] in q['classesE']
  else: assert not q['witness']

def predicate_prose(c,edges,ce,sigma=None):
 ok,_=e.observed(c,edges,sigma)
 return f'Observed predicate {ok}; CEI={ce if ok else 0}.'

def prose(data):
 out=[]
 for i,item in enumerate(data):
  validate(item);f=item['fixture']
  for v in ('plant','replacement'):
   q=item[v]
   if q['status']!='EXHAUSTED':out.append(f'{i} {v}: UNKNOWN cap');continue
   out.append(predicate_prose(f['c'] if v=='plant' else f['replacement'],f['edges'],q['CE']))
   out.append(predicate_prose(f['c'] if v=='plant' else f['replacement'],f['edges'],q['CE'],q['wrong_sigma']))
   out.append(f"{i} {v} N{f['n']}/A{f['a']} {'LF4' if f['lf'] else 'TC'}: C0={q['C0']}, CE={q['CE']}, CEI={q['CEI']}, equality bits={q['equality_bits']}, observed={q['observed_pass']}, classes={len(q['classes0'])}/{len(q['classesE'])}.")
 return '\n'.join(out)+'\n'

def integrity():
 f=e.fixture(5,2,1,1,466000200,6);item=e.case(f);validate(item);reference=e.normalized(item);refhash=e.digest(reference)
 altered={}
 for label in ['missing_key','duplicate_key','changed_action','multiplicity','map','report']:
  z=copy.deepcopy(reference)
  if label=='missing_key':z['plant']['C0']-=1
  elif label=='duplicate_key':z['plant']['C0']+=1
  elif label=='changed_action':z['fixture']['key']['U'][0]=next(x for x in e.domain(5,2)[0] if x!=z['fixture']['key']['U'][0])
  elif label=='multiplicity':
   k=next(iter(z['plant']['classes0']));z['plant']['classes0'][k]+=1
  elif label=='map':z['plant']['arrows'][0][0]=[z['plant']['arrows'][0][0][0],(z['plant']['arrows'][0][0][1]+1)%5]
  else:z['plant']['equality_bits']='corrupt'
  altered[label]={'rehash':e.digest(z),'caught_by_independent_comparison':z!=reference};assert e.digest(z)!=refhash
  try:validate(z);valid=True
  except (AssertionError,IndexError,KeyError):valid=False
  altered[label]['caught_by_local_validation']=not valid
 # Actual counter/report consumers, including nontrivial E and failed map.
 f2=copy.deepcopy(f);f2['edges']=[(0,0,0,0,1)];r2=e.case(f2)
 assert r2['plant']['CE']!=item['plant']['CE'] and prose([r2])!=prose([item])
 assert item['plant']['wrong_sigma_CEI']==0
 good=None
 for s in range(466000300,466000320):
  candidate=e.case(e.fixture(5,2,0,0,s,6))
  if candidate['plant']['observed_pass'] and candidate['plant']['CE']:
   good=candidate;break
 assert good
 q=good['plant'];g=good['fixture'];assert predicate_prose(g['c'],g['edges'],q['CE'])!=predicate_prose(g['c'],g['edges'],q['CE'],q['wrong_sigma'])
 empty=e.run(5,3,0,[[0,1],[0,1]],[(0,0,1,0,1)]);assert (empty['C0'],empty['CE'],empty['CEI'])==(0,0,0) and empty['equality_bits']=='undefined'
 cap=e.run(5,2,0,f['c'],f['edges'],cap=0.000000001);assert cap['status']=='UNKNOWN_CAP'
 pilot=[e.case(e.fixture(n,a,lf,0,466020000+n*100+a*10+lf,8)) for n,a,lf in [(5,2,0),(5,2,1),(6,3,1)]]
 again=[e.case(x['fixture']) for x in pilot]
 assert e.normalized(pilot)==e.normalized(again)
 for p in pilot:validate(p)
 result={'mutation_checks':altered,'changed_equality_prose':True,'failed_map_changes_CEI':True,'cap':'UNKNOWN_CAP','pilot_rebuild_match':True,'pilot_counters':len(pilot)*2,'empty_rebuild': 'fresh cases generated independently; no prior results consumed'}
 e.save('REHEARSAL.json',result)

def compare():
 main=json.loads((R/'generated/MAIN.json').read_text());rebuild=json.loads((R/'generated/REBUILD.json').read_text())
 ma=e.normalized(main);rb=e.normalized(rebuild);assert ma==rb
 for item in main:validate(item)
 summary=prose(main);summary2=prose(rebuild);assert summary==summary2
 (R/'generated/NUMERICAL_PROSE.txt').write_text(summary)
 result={'cases':len(main),'counter_and_histogram_rebuild_match':True,'prose_match':True,'main_digest':e.digest(ma),'rebuild_digest':e.digest(rb),'positive_witnesses_checked':sum(q[v].get('CE',0)>0 for q in main for v in ['plant','replacement']),'zero_certificates':sum(q[v].get('CE')==0 for q in main for v in ['plant','replacement']),'counts':{'observed_pass':sum(q[v].get('observed_pass',False) for q in main for v in ['plant','replacement']),'C0_positive':sum(q[v].get('C0',0)>0 for q in main for v in ['plant','replacement']),'CE_positive':sum(q[v].get('CE',0)>0 for q in main for v in ['plant','replacement'])}}
 e.save('COMPARISON.json',result)
if __name__=='__main__':
 if sys.argv[1]=='integrity':integrity()
 elif sys.argv[1]=='compare':compare()
