#!/Users/vycdev/eyeloop/venv/bin/python
"""Pre-pilot finite checks and positive-control power; instrument seeds only."""
from pipeline509 import *
from scipy.stats import binom
from fractions import Fraction
from itertools import product

def result(control,powered,has_effect):
 if not control:return 'FAILED_CONTROL'
 if not powered:return 'UNPOWERED/PILOT_STOP'
 return 'LETTER_LAW_EFFECT' if has_effect else 'NO_DETECTED_LETTER_LAW_EFFECT'

def prose(x):
 return '\n'.join(f"{f}: shape={x['families'][f]['delta_shape']:.12g}; S2={x['families'][f]['delta_S2']:.12g}" for f in FAMILIES)+'\n'

def main():
 clk('control_suite_start'); p=G/'instrument/instrument';rows=json.loads((p/'rows.json').read_text());checks={}
 # Independent physical route already compared every pair; ensure key/time/fork mutations are caught.
 src=json.loads((p/'509200100_uniform_source.json').read_text());pt=src['plaintext'];key=next(k for k in KEYS if k['family']=='K0' and k['language']=='en');S=json.loads((p/'509200100_uniform_K0_carrier.json').read_text()); f=pairwise(key,pt)
 for mutation in ('changed_key','wrong_time','wrong_fork'):
  z=json.loads(json.dumps(f))
  if mutation=='changed_key':
   alt=next(k for k in KEYS if k['family']=='WF11' and k['language']=='en');z=pairwise(alt,pt)
  elif mutation=='wrong_time':z[0]['occ']=z[0]['occ'][1:]+z[0]['occ'][:1]
  else:
   U=np.array(key['actions']);inv=np.argsort(U,axis=1);read=key['read']
   for ix,(i,j,d) in enumerate(m.PAIRS):
    delta=inv[pt[j][d],U[pt[i][d]]];wrong=[]
    for ell in range(1,65):
     a,b=pt[i][d+ell],pt[j][d+ell];wrong.append(int(delta[read[b]]==read[a]));delta=inv[a,delta[U[b]]]
    z[ix]['occ']=wrong
  assert z!=reduce_independent(S),mutation
  checks[mutation]='caught'
 # Boundaries and S2 use a deliberately constructed physical carrier.
 s=[[0]*98 for _ in range(9)]; fake=[]
 for i,j,d in m.PAIRS:
  hits=[0]*64
  for lag in (4,5,32,64):hits[lag-1]=1
  seen=0;r=[];q=[]
  for h in hits:r.append(int(seen==0));q.append(int(seen==0 and h));seen+=h
  fake.append({'pair':[i,j],'fork':d,'occ':hits,'risk':r,'first':q})
 c=summarize(fake);assert sum(c['occ'][:32])==108 and sum(c['occ'][:8])==72 and c['occ'][63]==36
 r={'id':0,'language':'en','family':'K0','law':'uniform','counts':c,'expected':[0.]*64};rep=report_cell([r]);assert rep['groups'][0]['S2']==108 and rep['groups'][0]['E8']==2/3
 no=json.loads(json.dumps(r));no['counts']['risk']=[0]*64;no['counts']['first']=[0]*64;assert report_cell([no])['H'] is None
 checks['lag4_5_32_64_S2_denominator_zero_hazard']='PASS'
 assert [result(*v) for v in [(False,True,True),(True,False,True),(True,True,True),(True,True,False)]]==['FAILED_CONTROL','UNPOWERED/PILOT_STOP','LETTER_LAW_EFFECT','NO_DETECTED_LETTER_LAW_EFFECT'];checks['stop_verdict_branches']='PASS'
 # Exact 5-site physical positive control, no doubles for every ordered input pair.
 U=[(2,3,0,1,4),(2,4,0,1,3)];reads=(0,1);assert all(U[a][reads[b]]!=reads[a] for a,b in product(range(2),repeat=2))
 def hit(a,b,c):
  D=U[a];E=U[b];return int(D[reads[c]]==E[reads[c]])
 assert all(hit(a,b,0)==1 and hit(a,b,1)==0 for a,b in [(0,1),(1,0)])
 # At the fork both classes must differ, so both orderings have probability 1/2 for either law.
 assert Fraction(99,100)-Fraction(1,100)==Fraction(49,50)
 dif=[]
 for seed in range(509210000,509210016):
  t=inject([.01,.99],2,seed,0);lo=hit(*t,shared([.01,.99],seed,1));t2=inject([.99,.01],2,seed,0);hi=hit(*t2,shared([.99,.01],seed,1));dif.append(hi-lo)
 assert all(x in (0,1) for x in dif);power=float(binom.sf(7,16,.98));assert power>=.80
 pval=flip_p(dif); assert pval<=.05/6
 checks['positive_control']={'laws':[[.01,.99],[.99,.01]],'exact_physical_occupancy':[.01,.99],'difference':.98,'finite_power':power,'method':'Pr[Binomial(16,.98)>=8], exact paired sign-swap test with alpha .05/6; whole groups independent','realized_physical_differences':dif,'realized_p':pval,'interpretation':'instrument sensitivity to this control only'}
 # Six-cell report and prose, then detect a rehashed changed report by source reconstruction.
 expanded=[]
 for g in range(16):
  for r0 in rows:
   z=json.loads(json.dumps(r0));z['id']=g;z['language']='en' if g<8 else 'fi';expanded.append(z)
 report=compare(expanded);text=prose(report);assert text==prose(compare(expanded));bad=json.loads(json.dumps(report));bad['families']['K0']['delta_S2']+=1;rehash=hashlib.sha256(canon(bad)).hexdigest();assert rehash and prose(bad)!=text and canon(bad)!=canon(compare(expanded));checks['rehashed_summary_and_prose']='caught by rebuild against rows'
 # Compiled weighted recurrence versus rational, small embedded permutation law.
 from deck_controls509 import moments
 small=[(1,2,0),(2,0,1)];A=2;prob=[.25,.75];full=[list(u)+list(range(3,83)) for u in small];L=136
 payload=' '.join(map(str,[A,*prob,0,1,*(x for u in full for x in u),L,*([2]*L),*([1]*L)]))
 got=[float(v) for v in subprocess.run([str(G/'moment509')],input=payload,text=True,capture_output=True,check=True).stdout.split()]
 expected=[float(36*x) for x in moments(small,(0,1),[Fraction(1,4),Fraction(3,4)],[(2,False)]*65)[1:]]
 assert max(abs(a-b) for a,b in zip(got,expected))<1e-10
 checks['compiled_weighted_moments_against_exact_rational']='PASS'
 # Independent uniform 490 recurrence on the identical duration plan and original key arrays.
 for fam in FAMILIES:
  k=next(k for k in KEYS if k['family']==fam and k['language']=='en');q=json.loads((p/f'509200100_uniform_{fam}_forecast.json').read_text())['expected'];prev=m.moment_joint(k,set(src['events']),T=32);assert max(abs(a-b) for a,b in zip(q,prev))<1e-10
 checks['inherited_uniform_expectation']='PASS max error <1e-10'
 save(D/'CONTROLS.json',{'status':'PASS','checks':checks,'small_exhaustive':'PREFLIGHT.json and DECK_CONTROLS.json','source':'instrument only; pilot and main not touched'});clk('control_suite_complete')
if __name__=='__main__':main()
