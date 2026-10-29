"""Pre-draw saved/synthetic rehearsals and unscored mechanical four-pair run."""
from common import *
import analysis,stats,physical,independent,capability,copy,itertools
import numpy as np
from fractions import Fraction
from scipy.stats import binom

def fake(seed,n=48,good=True):
 out=[]
 for j in range(n):
  for arm in ['SG4','TB3']:
   s=copy.deepcopy(seed);low=j<max(2,n//16)
   s.update(id=arm,trial=248800000+j,control=False,language='fi' if j%2 else 'en',stage='REHEARSAL ONLY',S2=60 if low else 70,E8=.7 if arm=='TB3' or not good else .2,C6=33,doubles=0,hits={k:True for k in THRESHOLDS},joint=True)
   s.update({k:v+(-1 if low else 1)*max(.001,abs(v)*.01) for k,v in SCALAR_EYE.items()})
   s.update({k:v+(-.00001 if low else .00001) for k,v in zip(MARGINAL_NAMES,MARGINAL_EYE)})
   s.update(bins=[4,8,s['S2']-12,0,0]);s.update(stats.predicates(s));out.append(s)
 return out

def rehearse(seed):
 ss=fake(seed);p=analysis.stage(ss);assert p['pass_binding']
 cap={'status':'REHEARSAL PASS','pass_capability':True,'pilot_n':48};bad={'status':'REHEARSAL FAIL','pass_capability':False,'pilot_n':None}
 failed=[]
 for criterion in p['binding']['criteria']:
  c=copy.deepcopy(p['cells']['SG4']);t=copy.deepcopy(p['paired_test'])
  if criterion.startswith('floor '):c['card']['structure'][criterion[6:]]['pass']=False
  elif criterion=='zero adjacent doubles':c['card']['doubles']=1
  elif criterion=='S2 interval contains66':c['S2']['inside']=False
  elif criterion=='median b>=110.904':c['card']['scalars']['b']['median']=110.903999
  elif criterion=='mean E8 decrease>0':t['mean_difference']=0
  elif criterion=='sign p<.01':t['p']=.01
  z=analysis.bound(c,t);assert z['reasons']==[criterion];failed.append(criterion)
  # Exercise failed pilot through actual JSON/CSV/report finalizer too.
  pp=copy.deepcopy(p);pp['binding']=z;pp['pass_binding']=False
  dest=GEN/'rehearsal'/criterion.replace('/','_')
  d=analysis.finalize(dest,dest/'report.md',cap,pp,None,{'status':'REHEARSAL'},ss);assert d['label']=='NONE'
  assert json.loads((dest/'PILOT.json').read_text())['binding']['reasons']==[criterion]
 fail=analysis.stage(fake(seed,good=False));assert not fail['pass_binding']
 main=analysis.stage(fake(seed,128));assert main['pass_binding']
 badmain=copy.deepcopy(main);badmain['pass_binding']=False
 for label,ca,pi,ma in [('CAPABILITY FAIL',bad,None,None),('NONE',cap,fail,None),('CANDIDATE',cap,p,main),('SHIFT ONLY',cap,p,badmain)]:
  dest=GEN/'rehearsal'/label;d=analysis.finalize(dest,dest/'report.md',ca,pi,ma,{'status':'REHEARSAL'},ss)
  assert d['label']==label and label in (dest/'report.md').read_text()
  assert len(list(analysis.csv.DictReader((dest/'CASES.csv').open())))==len(ss)
 assert analysis.route(cap)['pilot']=='AUTHORIZED' and analysis.route(cap,p)['main']=='AUTHORIZED'
 boundary=fake(seed)
 for s in boundary:s['hits']={k:s['trial']<248800005 for k in THRESHOLDS}
 assert analysis.stage(boundary)['pass_binding']
 for s in boundary:
  if s['trial']==248800004 and s['id']=='SG4':s['hits']['closures']=None
 assert not analysis.stage(boundary)['pass_binding']
 # Sign exact inclusive arithmetic through main n128, including all-tied floor.
 signs=0
 for n in range(129):
  for k in range(n+1):
   z=stats.paired_shift([1.]*k+[-1.]*(n-k))
   assert abs(z['p']-binom.sf(k-1,n,.5))<1e-14;signs+=1
 assert stats.paired_shift([0.]*48)['attainable_raw_floor']==1
 assert stats.paired_shift([1.]*7+[0.]*41)['p']==2**-7
 assert stats.paired_shift([1e-13,-1e-13])['ties']==2
 # Exhaustive finite oracle for exact rational paired-magnitude decisions.
 r=np.random.default_rng(248910001);exact=0
 for n in range(1,13):
  for trial in range(8):
   ds=[Fraction(int(r.integers(-20,21)),int(r.integers(1,30))) for _ in range(n)]
   obs=sum(ds);num=sum(sum(a*x for a,x in zip(signs,ds))>=obs for signs in itertools.product([-1,1],repeat=n));den=2**n
   reject,cert=capability.magnitude_decision(ds)
   assert reject==(num*100<den),(ds,num,den,cert)
   assert cert['lower']<=num/den<=cert['upper'];exact+=1
 return dict(status='PASS',all_single_criterion_failures=failed,all_label_controller_receipt_finalizer_branches=True,strict_p_boundary=True,UNKNOWN_floor_not_credited=True,balanced_stage_counts=True,exact_sign_configurations=signs,exhaustive_rational_permutation_cases=exact,no_fresh_draw_before_rehearsal=True)

def main():
 clock('Stage2 before saved fixture preparation')
 source=ROOT/'results/marathon17_20261029/generated/saved_fixtures_packets.jsonl'
 qs=[q for q in rows(source) if q['id'] in ['SG4','TB3'] and not q['control']]
 with (GEN/'fixture_node.log').open('w') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/'verify_fixture.cjs'),str(source)],stdout=f,stderr=f,check=True,env=env())
 ss=[];chars=0;cells=0
 for q in qs:
  s=stats.score(q);ss.append(s);m=physical.Machine(q['key'])
  for pt,ct in zip(q['pt'],q['S']):assert m.codec(ct)[0]==pt;assert m.codec(pt,False)[0]==ct;chars+=len(pt)
  for k,v in independent.measure(q,OPEN).items():assert abs(v-s[k])<1e-8;cells+=1
 for q in json.loads((GEN/'tiny_hands.json').read_text()):
  m=physical.Machine(q['key']);out,states=m.codec(q['input'],False,True)
  assert out==q['out'] and states==q['states'] and m.codec(out)[0]==q['input']
 rehearsal=rehearse(ss[0]);save('REHEARSAL.json',rehearsal)
 prep=dict(status='PASS',saved238_packets=len(qs),independent_roundtrip_characters_per_direction=chars,independent_scalar_cells=cells,tiny=read('TINY.json'),rehearsal=rehearsal)
 save('PREPARATION.json',prep);clock('Stage2 preparation checkpoint PASS before any fresh draw')
 clock('Stage2 before unscored mechanical4pair runtime pilot')
 started=time.monotonic();jobs=[dict(id=a,trial=t,control=False,stage='unscored mechanical') for t in balanced(248700000,4) for a in ['SG4','TB3']]
 qq=node('mechanical',jobs,'mechanical',600);node_seconds=time.monotonic()-started
 started=time.monotonic()
 for q in qq:
  assert 'H' not in q and 'values' not in q
  m=physical.Machine(q['key'])
  for pt,ct in zip(q['pt'],q['S']):assert m.codec(ct)[0]==pt;assert m.codec(pt,False)[0]==ct
 verify_seconds=time.monotonic()-started
 # Endpoint/detector timing only on SAVED fixtures; mechanical packets never scored.
 started=time.monotonic()
 for q in qs:stats.score(q)
 saved_score_per_packet=(time.monotonic()-started)/len(qs)
 # Large safety allowance for detector generation and independent validation.
 per_pair=(node_seconds+verify_seconds)/4+2*saved_score_per_packet+5
 forecast128=(48+128)*per_pair+600
 remaining=CAP-clock('Stage2 before forecast and main-size choice')
 main_n=128 if forecast128+900<remaining else 96
 forecast=(48+main_n)*per_pair+600
 assert forecast+900<remaining,'time limit prevents a main even at96'
 save('RUNTIME.json',dict(status='PASS',mechanical_pairs=4,mechanical_trials=[x['trial'] for x in jobs[::2]],mechanical_node_seconds=node_seconds,mechanical_independent_verify_seconds=verify_seconds,mechanical_never_scored=True,saved_scoring_per_packet_seconds=saved_score_per_packet,safety_extra_seconds_per_pair=5,forecast_pilot_plus_main_seconds=forecast,forecast128_seconds=forecast128,main_n=main_n,remaining_seconds_at_choice=remaining,workers=1))
 assert main_n==128,'n96 requires additional pre-draw proxy calculation'
 clock('Stage2 mechanical runtime checkpoint PASS')

if __name__=='__main__':main()
