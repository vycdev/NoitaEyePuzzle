from common import *
import copy
from fractions import Fraction
from analysis import score,sign,finalizer,screen_flags
import stats as S
from physical import verify
SAVED=Path('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/tb3_fresh_onset_baseline_20261029/generated/main_v2_packets.jsonl')

def run():
 clock('Stage1 ideas checkpoint');clock('Stage2 capability before preparation')
 for d in ['tmp','cache','rehearsal']:(GEN/d).mkdir(parents=True,exist_ok=True)
 manifest=read_root=ROOT/'results/tb3_fresh_onset_baseline_20261029/CLOSED_OUTPUT_SEAL_V2.json'
 expect=next(x for x in json.loads(manifest.read_text())['files'] if x['path']==str(SAVED))
 assert pin(SAVED)==expect;save('INPUTS.json',dict(reference=expect,producer=pin(manifest)))
 allq=[q for q in rows(SAVED) if q['id']=='TB3'];assert len(allq)==256
 chosen=[]
 for l in ['en','fi']:chosen+=sorted([q for q in allq if q['language']==l],key=lambda q:q['trial'])[:16]
 chosen.sort(key=lambda q:q['trial']);save('FIXTURE_SELECTOR.json',dict(trials=[q['trial'] for q in chosen],n=32,rule='first16 EN and16 FI by trial; no score selection'))
 jobs=[dict(base=q,job=dict(id=a,trial=q['trial'],stage='saved_fixture',control=False)) for q in chosen for a in ['TB3',*ARMS]]
 fixtures=node('fixture',jobs,'fixtures',1500)
 assert len(fixtures)==160
 checks=[];scores=[]
 for q in fixtures:
  if q['id']=='TB3':original=next(x for x in chosen if x['trial']==q['trial']);assert q['S']==original['S']
  scores.append(score(q));checks.append(verify(q))
 with (GEN/'fixture_scores.jsonl').open('x') as f:
  for s in scores:f.write(json.dumps(clean(s))+'\n')
 # Verify the actual original source law, before applying any hard source condition.
 # Original salt234 and original purpose-tagged source/key trials replay every fixture.
 os.environ['EDIT_NAMESPACE']='234000000'
 rjobs=[{k:q[k] for k in ['id','trial','source_trial','key_trial','m','level','c','stage']} for q in chosen]
 replay=node('replay-source',rjobs,'source_support',1200)
 del os.environ['EDIT_NAMESPACE']
 for x,y in zip(replay,chosen):
  assert x['pt']==y['pt'] and x['key']==y['key'] and x['S']==y['S'] and x['edits']==y['edits'] and x['rejected_plans']==y['rejected_plans']
 support=dict(status='PASS',source_law='Original arm-A plus last-write-wins BE3',cases=len(chosen),arms=ARMS,alphabet_lengths_tree=True,all_accepted_and_rejected_plans_replayed=True,positive_mass='Every base-window start, uniform substitution, motif plan and finite BE3 plan has positive proposal probability. Replayed accepted plans survive the exact tree rejection. All arms use this identical supplied source; no likelihood imposing pre-BE3 motif survival or extra mandatory motifs is used.',limitation='A source-support certificate is not a proof of positive population frequency for every encoder structure threshold; the latter are empirical screen outcomes.')
 save('SOURCE_SUPPORT.json',support)
 # independent return/scalar calculations on fixed first2EN+2FI per arm
 C=load('counter271',ROOT/'results/canonical_saved_card_census_20261029/counters.py');X=load('scalar271',ROOT/'results/exact_rational_scalar_census_20261029/scalars.py')
 audited=0
 for a in ['TB3',*ARMS]:
  for l in ['en','fi']:
   for q in [z for z in fixtures if z['id']==a and z['language']==l][:2]:
    s=next(z for z in scores if z['id']==a and z['trial']==q['trial']);z=C.lag_count(q['S'])
    assert z['lag_counts']==s['lag_counts'] and z['opportunities']==s['opportunities'] and z['counts']==s['bins'] and z['S2']==s['S2'] and z['E8']==s['E8']
    assert abs(float(X.b(q['S']))-s['b'])<1e-9 and abs(float(X.c6(q['S']))-s['C6'])<1e-9
    assert C.marginals(z['counts'],z['bin_opportunities'])==[s[k] for k in MARGINAL_NAMES] or all((v is None and s[k] is None) or abs(v-s[k])<1e-12 for v,k in zip(C.marginals(z['counts'],z['bin_opportunities']),MARGINAL_NAMES))
    audited+=1
 save('PREPARATION.json',dict(status='PASS',fixture_packets=len(fixtures),physical_characters=sum(checks),source_support=32,independent_counter_packets=audited))
 # Rehearse production controller and actual exporters before any scientific seal.
 ss=[]
 for a in ['TB3',*ARMS]:
  z=[s for s in scores if s['id']==a]
  subset=[]
  for l in ['en','fi']:subset += [x for x in z if x['language']==l][:8]
  ss+=subset
 ok=finalizer(ss,'screen');assert ok['status']=='PASS'
 tests={'actual_saved_screen':ok,'empty':finalizer([],'screen'),'duplicate':finalizer(ss+[ss[0]],'screen')}
 assert tests['empty']['status']=='INCOMPLETE' and tests['duplicate']['status']=='DISCREPANCY'
 corrupt=copy.deepcopy(ss);corrupt[0]['S2']+=1;tests['corrupt']=finalizer(corrupt,'screen');assert tests['corrupt']['status']=='DISCREPANCY'
 missing=copy.deepcopy(ss);del missing[0]['S2'];tests['missing_field']=finalizer(missing,'screen');assert tests['missing_field']['status']=='DISCREPANCY'
 # Threshold fixtures make every screen floor pass, then each one fail alone.
 mock=copy.deepcopy(ok['result']['cells']['TB3']);ref=copy.deepcopy(mock)
 mock['E8']['median']=.2;ref['E8']['median']=.5;mock['E8']['n']=mock['n'];mock['card']['doubles']=0
 for v in mock['card']['structure'].values():v['pass']=True
 mock['card']['scalars']['b']['pass']=True;mock['C6']['inside']=True;mock['S2']['inside']=True
 flags=screen_flags(mock,ref);assert all(flags.values());floor_cases=[]
 for k in flags:
  bad=copy.deepcopy(mock)
  if k=='zero_doubles':bad['card']['doubles']=1
  elif k in bad['card']['structure']:bad['card']['structure'][k]['pass']=False
  elif k=='b':bad['card']['scalars']['b']['pass']=False
  elif k in ['C6','S2']:bad[k]['inside']=False
  else:bad['E8']['median']=.6
  f=screen_flags(bad,ref);assert not f[k] and sum(not v for v in f.values())==1;floor_cases.append(k)
 # All pilot/controller receipt outcomes through actual finalizer and strict test.
 pilot_scores=[s for s in scores if s['id'] in ['TB3','RA12','RP16']]
 tests['actual_saved_pilot']=finalizer(pilot_scores,'pilot',['RA12','RP16']);assert tests['actual_saved_pilot']['status']=='PASS'
 # Exact-tail calculator and Holm exhaustive fixtures, including tied scores.
 tails=0
 for n in range(33):
  for p in range(n+1):
   d=[Fraction(1)]*p+[-Fraction(1)]*(n-p)+[Fraction(0)]*(32-n)
   z=sign(d);assert z['p']==sum(math.comb(n,j) for j in range(p,n+1))/2**n;tails+=1
 assert S.holm([.001,.006])==[.002,.006] and S.holm([.005,.006])==[.01,.01]
 for n,z in tests.items():save('generated/rehearsal/'+n+'.json',z)
 save('REHEARSAL.json',dict(status='PASS',floor_failures=floor_cases,sign_configurations=tails,export_branches={k:v['status'] for k,v in tests.items()},candidate_none_and_powerstop='controller branch fixtures below in capability',limits='Saved-data rehearsal, no fresh science credit'))
 return allq,fixtures,scores
if __name__=='__main__':run()
