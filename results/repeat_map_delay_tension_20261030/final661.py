"""Actual serialized-row finalizer, renderer, exact paired tests and power."""
from study661 import *
from scipy.stats import binom
WEIGHTS={'REPAIRED':{'Context':2,'Letter-dependent':-1,'Heavy':-1},'TENSION_HOLDS':{'Context':-2,'Letter-dependent':2}}
def paired(a,b):
 assert len(a)==len(b)
 w=sum(bool(x) and not bool(y) for x,y in zip(a,b));l=sum(bool(y) and not bool(x) for x,y in zip(a,b));m=w+l
 return dict(wins=w,losses=l,both=sum(bool(x) and bool(y) for x,y in zip(a,b)),neither=sum(not bool(x) and not bool(y) for x,y in zip(a,b)),zero_discordance=m==0,ties=len(a)-m,n=len(a),p=float(binom.sf(w-1,m,.5)) if m else 1.)

def finalizer(rs,status=None,order=None):
 order=order or ORDER;out={}
 for scope in ('all','en','fi'):
  rr=[r for r in rs if scope=='all' or r['language']==scope];by={(r['id'],r['trial']):r for r in rr}
  ts=sorted(t for a,t in by if a=='K0' and ('R_6_3',t) in by)
  val=lambda a,f,tt:[by[a,t][f] for t in tt]
  test=paired(val('K0','E',ts),val('R_6_3','E',ts));below=test['p']<.01;arms=[];kn=sum(r['id']=='K0' for r in rr);ke=sum(r['id']=='K0' and r['E'] for r in rr);rn=sum(r['id']=='R_6_3' and r['E'] for r in rr)
  for a in order:
   if a=='K0' or a=='R_8_0':continue
   tt=sorted(t for name,t in by if name==a and ('K0',t) in by);n=len(tt)
   if not n:continue
   ae=sum(val(a,'E',tt));ct=paired(val(a,'group_corner',tt),val('K0','group_corner',tt))
   ok=ae>=4 and ae*kn>=ke*n and ct['p']<.01
   arms.append(dict(arm=a,n=n,E=ae,K0_full_E=ke,K0_full_n=kn,corner_test=ct,qualifies=ok))
  good=[z['arm'] for z in arms if z['qualifies']]
  if status in ('FAILED_CONTROL','UNPOWERED','DEFINITION_ARTEFACT'):v=status;winner=None
  elif below and good:v='REPAIRED';winner=good[0]
  elif below:v='TENSION_HOLDS';winner=None
  elif rn>=4:v='NO_TENSION';winner=None
  else:v='INCONCLUSIVE';winner=None
  K=[r for r in rr if r['id']=='K0'];R=[r for r in rr if r['id']=='R_6_3'];k=sum(r['E'] for r in K);r=sum(r['E'] for r in R)
  klo,khi=cp(k,len(K),.025);rlo,rhi=cp(r,len(R),.025)
  ratio='INF' if r==0 and k else (None if r==0 else (k/len(K))/(r/len(R)))
  ci=[klo/rhi if rhi else 'INF',khi/rlo if rlo else 'INF']
  out[scope]=dict(verdict=v,repair_arm=winner,weights=WEIGHTS.get(v,{}),R63_below_K0=test,delayed_arms=arms,likelihood_ratio=dict(K0_E=k,K0_n=len(K),R63_E=r,R63_n=len(R),estimate=ratio,conservative_exact95=ci,method='P(E|K0)/P(E|R63); simultaneous97.5% exact marginal intervals,Bonferroni>=95% ratio interval; permits within-block dependence.'))
 return out

def markdown(z):
 out=['|Scope|Verdict|Repair arm|K0-only E|R63-only E|Zero discordance|Paired p|E likelihood ratio K0:R63 (95%)|','|---|---|---|---:|---:|---|---:|---|']
 for s in ('all','en','fi'):
  v=z[s];t=v['R63_below_K0'];lr=v['likelihood_ratio'];out.append('|'+ '|'.join(map(str,[s,v['verdict'],v['repair_arm'],t['wins'],t['losses'],t['zero_discordance'],t['p'],str(lr['estimate'])+' '+str(lr['conservative_exact95'])]))+'|')
 return '\n'.join(out)+'\n'

def fixture(ke,re,repair=False):
 out=[]
 for t in range(256):
  lang='en' if t%2==0 else 'fi'
  for a in ORDER:
   e=(t//2<ke if a=='K0' else t//2<re if a=='R_6_3' else t//2<max(ke,4) if repair and a=='R_6_2' else False)
   corner=e or (a!='K0' and t//2<80)
   out.append(dict(id=a,trial=t,language=lang,E=e,group_corner=corner))
 return out

def controls():
 clock('stage3_controls_before');cases=[]
 specs=[('TENSION_HOLDS',10,0,False,None),('REPAIRED',10,0,True,None),('NO_TENSION',4,4,False,None),('INCONCLUSIVE',0,0,False,None),('FAILED_CONTROL',10,0,False,'FAILED_CONTROL'),('UNPOWERED',10,0,False,'UNPOWERED'),('DEFINITION_ARTEFACT',10,0,False,'DEFINITION_ARTEFACT')]
 for expected,k,r,repair,status in specs:
  serialized=json.dumps(fixture(k,r,repair),sort_keys=True);rs=json.loads(serialized);z=finalizer(rs,status);assert all(z[s]['verdict']==expected for s in z),(expected,z)
  text=markdown(z);assert [l.split('|')[1] for l in text.splitlines()[2:]]==['all','en','fi']
  # Canonical rows survive sortedJSON and reversed physical storage, frozenarm order untouched.
  assert finalizer(list(reversed(rs)),status)==z and markdown(finalizer(json.loads(json.dumps(rs,sort_keys=True)),status))==text
  cases.append(dict(expected=expected,status=status,ke=k,re=r,repair=repair,rendered=text))
 # Exact paired tail independent enumeration; ties explicitly leave p1.
 for n in range(21):
  for w in range(n+1):
   exact=sum(math.comb(n,k) for k in range(w,n+1))/2**n if n else 1.
   scipy=float(binom.sf(w-1,n,.5)) if n else 1.;assert abs(exact-scipy)<1e-13
 assert paired([False]*10,[False]*10)['p']==1 and paired([True]*10,[True]*10)['zero_discordance']
 # Independent mechanics fixtures unchanged by the new experiment; serialNode before any timing/fresh groups.
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'controls661.cjs')],check=True,env=env(),timeout=600)
 save('FINALIZER_CONTROLS.json',cases);save('CONTROLS.json',dict(status='PASS',verdict_branches=7,serialized_cases=len(cases),exact_tails=231,zero_ties='p1 both neither and all-both',logic_repairs=1,formatting_repairs=0,readable_unknown_text=False));clock('stage3_controls_checkpoint')

def exact_power(n,joint):
 pk=.001-joint;pr=.0001-joint;rate=pk+pr;ans=0.;mass=0.
 for m in range(0,min(n,200)+1):
  prob=float(binom.pmf(m,n,rate));mass+=prob
  cut=next((w for w in range(m+1) if float(binom.sf(w-1,m,.5))<.01),m+1)
  ans+=prob*float(binom.sf(cut-1,m,pk/rate))
 return ans,1-mass

def power(n=16384,destination='POWER.json'):
 import numpy as np
 clock('stage3_power_before');rng=np.random.default_rng(661030000);mcs=1000000;result=[]
 for q in (0.,.00005,.0001):
  draws=rng.multinomial(n,[.001-q,.0001-q,q,1-.001-.0001+q],size=mcs);w,l,both,neither=draws.T;m=w+l
  p=binom.sf(w-1,m,.5);p=np.where(m==0,1.,p)
  # Full-rule success is either directional conclusion. All repair predicates select between
  # REPAIRED and TENSION_HOLDS only AFTER below; their union has exactly this indicator.
  successful=p<.01;counts={'TENSION_HOLDS':int(successful.sum()),'NO_TENSION':int(((~successful)&((l+both)>=4)).sum()),'INCONCLUSIVE':int(((~successful)&((l+both)<4)).sum())};exact,residual=exact_power(n,q)
  assert sum(counts.values())==mcs
  result.append(dict(joint_E=q,power=float(successful.mean()),Monte_Carlo_exact95=cp(int(successful.sum()),mcs),exact_finite_power=exact,omitted_probability_bound=abs(residual),zero_discordance=int((m==0).sum()),verdict_counts=counts))
 minimum=min(r['exact_finite_power'] for r in result);z=dict(n=n,planning_K0=.001,planning_R63=.0001,paired_overlap_sensitivity=result,minimum_exact_power=minimum,status='PASS' if minimum>=.8 else 'UNPOWERED',power_event='Whole-rule directional conclusion in{TENSION_HOLDS,REPAIRED}. With no source repair feasible, delayedarms may change which successful label is emitted but cannot change membership in that union. Exact p and all zero ties handled; no count threshold added toTENSION_HOLDS.',simulation_samples=mcs,seed=661030000,paired_dependence='Frechet endpoints and midpoint; maximumdiscordance atjoint0 minimizes tested power.',language_power='Pooled allocation binds; language results separately descriptive and no additional power claim.')
 save(destination,z);clock('stage3_power_checkpoint');return z
if __name__=='__main__':
 if sys.argv[1]=='controls':controls()
 elif sys.argv[1]=='power':power(int(sys.argv[2]) if len(sys.argv)>2 else 16384)
