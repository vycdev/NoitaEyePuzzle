from common748 import *
from final748 import *
import numpy as np
from scipy.stats import binom
def cap(n,ka,kb):
 z=I.necessary_cap(n,ka,kb);z['minimum_unconstrained_p_exact']='2^(-'+str(n)+')';z['scope']='Fixed rounded planning margins only, not an event-count gate; independent and nested are scenarios, not asserted true arm coupling';return z
def exact_hold_power(n,p1=.03,p0=.03,coupling='independent'):
 both=p1*p0 if coupling=='independent' else min(p1,p0);q=p1+p0-2*both
 if not q:return float(holds(0,0,n))
 theta=(p1-both)/q;power=0
 for m in range(n+1):
  pm=float(binom.pmf(m,n,q))
  if pm<1e-17:continue
  lo,hi=0,m+1
  while lo<hi:
   mid=(lo+hi)//2
   if mid<=m and holds(mid,m-mid,n):hi=mid
   else:lo=mid+1
  power+=pm*float(binom.sf(lo-1,m,theta))
 return power
def controls():
 clock('power_controls_before');st=dict(items=[],repairs=load(P/'REPAIRS.json'),validation_mismatches=0,complete=True,selected=['X'],instrument_pass=True,reachable=True)
 exact=exact_hold_power(1024);rng=np.random.default_rng(748005000);labels=collections.Counter();count=2000
 # Serialized real-count adapter -> same paired score/exact-tail decision path.
 for row in rng.multinomial(1024,[.03*.97,.97*.03,.03*.03,.97*.97],size=count):
  w,l,both,none=map(int,row);z=json.loads(canonical(dict(w=w,l=l,n=1024,wn=20,ln=0,nn=512,j=0)));label,ds=from_counts(**z,st=st);labels[label]+=1
 empirical=(labels['FLAT_HOLDS']+labels['FLAT_GAINS'])/count;assert abs(empirical-exact)<.04
 for n in (64,128,256,512,1024):
  for w,l in [(0,0),(3,3),(0,7),(7,0),(n//8,n//8)]:assert holds(w,l,n)==(score_lower(w,l,n)>=-.02)
 assert cap(6,6,0)['maximally_nested']['p']>=.01 and cap(7,7,0)['maximally_nested']['p']<.01
 save('POWER_CONTROLS.json',dict(status='PASS',equal3percent_exact_paired_score_hold_power=exact,owner_about_point83_checked=True,simulation=dict(draws=count,labels=dict(labels),empirical_whole_keep_power=empirical,seed=748005000),all_score_boundary_checks=True,exact_tail_6_vs7=True,score_scope='nominal95 paired score, not finite-sample exact; exact conditional multinomial power is for this frozen rule'))
 clock('power_controls_checkpoint')
def instrument(rows):
 z=paired(rows,'R_6_3','K0');p=pairs(rows,'K0','R_6_3');plus=sum(a['total']>b['total'] for a,b in p);minus=sum(a['total']<b['total'] for a,b in p);v=dict(C5_R63_above_K0=z,total_K0_above_R63=dict(plus=plus,minus=minus,ties=len(p)-plus-minus,p=I.paired([True]*plus+[False]*minus,[False]*plus+[True]*minus)['p']));v['pass']=z['wins']>z['losses'] and z['p']<.01 and plus>minus and v['total_K0_above_R63']['p']<.01;return v
def pilot_power(rows,arms,n=1024,null_n=512):
 clock('pilot_power_before');groups=summarize(rows,['K0','R_6_3',*arms]);caps={}
 for a in arms:
  pa=groups[a+'/all']['C5']['count']/groups[a+'/all']['n'];pb=groups['K0/all']['C5']['count']/groups['K0/all']['n'];pn=groups[a+'_NULL/all']['C5']['count']/groups[a+'_NULL/all']['n'];caps[a]=dict(vsK0=cap(n,round(n*pa),round(n*pb)),vsNull=cap(null_n,round(null_n*pa),round(null_n*pn)),rates=dict(arm=pa,K0=pb,null=pn),hold_exact_independent=exact_hold_power(n,pa,pb),hold_exact_nested=exact_hold_power(n,pa,pb,'nested'))
 save('NECESSARY_TEST_CAPS.json',dict(main_n=n,null_n=null_n,arms=caps,binding='Only allocation itself binds necessary reachability: exact one-sided p<.01 needs7 favorable discordances. Pilot rare counts never gate. Shared-source coupling is empirical; both independent and nested scenarios reported before the whole-rule simulation.'))
 # Empirical complete source blocks, preserving both pairings. Match main's
 # null allocation with separate null-present and null-absent resampling.
 idx=collections.defaultdict(dict)
 for r in rows:idx[r['trial']][r['id']]=r
 full=[t for t,v in idx.items() if all(a+'_NULL' in v for a in arms)];other=[t for t,v in idx.items() if t not in full];rng=np.random.default_rng(748080000);st=state();st['selected']=arms;st['complete']=st['instrument_pass']=st['reachable']=True;labels=collections.Counter();per=collections.defaultdict(collections.Counter)
 for rep in range(1000):
  tnull=rng.choice(full,null_n,replace=True).tolist();tother=rng.choice(other or full,n-null_n,replace=True).tolist();ts=tnull+tother;ds=[]
  for a in arms:
   w=sum(idx[t][a]['C5'] and not idx[t]['K0']['C5'] for t in ts);l=sum(idx[t]['K0']['C5'] and not idx[t][a]['C5'] for t in ts);wn=sum(idx[t][a]['C5'] and not idx[t][a+'_NULL']['C5'] for t in tnull);ln=sum(idx[t][a+'_NULL']['C5'] and not idx[t][a]['C5'] for t in tnull);j=statistics.median(idx[t][a]['J']-idx[t]['K0']['J'] for t in ts);_,d=from_counts(w,l,n,wn,ln,null_n,j,st,a);ds.append(d);per[a][decision([d],st)]+=1
  labels[decision(json.loads(canonical(ds)),st)]+=1
 # A cost branch is reachable without rare event counts; a hold branch is
 # structurally reachable with n>=133 zero-discordance pairs and J retained.
 reachable=n>=7 and (n>=133 or any(caps[a]['vsK0']['maximally_nested']['reachable_at_fixed_margins'] and caps[a]['vsNull']['maximally_nested']['reachable_at_fixed_margins'] for a in arms))
 z=dict(status='PASS',main_n=n,null_n=null_n,draws=1000,seed=748080000,whole_rule_labels=dict(labels),whole_rule_label_intervals={k:event(v,1000) for k,v in labels.items()},per_arm={a:dict(c) for a,c in per.items()},coupling='Empirical paired whole source blocks; null-present pilot pool resampled to512 matched pairs; conditional plug-in, substantial32-null pilot rate uncertainty',reachable=reachable,no_rare_count_gate=True,necessary_caps_written_first=True,equal3percent_check=load(P/'POWER_CONTROLS.json')['equal3percent_exact_paired_score_hold_power']);save('POWER.json',z);clock('pilot_power_checkpoint');return z
if __name__=='__main__':controls()
