"""Post-seal independent arithmetic, policy and detector audit; no re-selection."""
from common import *
from collections import Counter
from fractions import Fraction as F
import copy
import decisions as D
def exacttail(good,n):
 p=[F(1)]
 for _ in range(n):
  q=[F(0)]*(len(p)+1)
  for i,v in enumerate(p):q[i]+=v/2;q[i+1]+=v/2
  p=q
 return sum(p[good:],F())
def rehearse():
 # Complete production finalizer branches on declared artificial score records.
 old=rows(GEN/'pilot_scores.jsonl') if (GEN/'pilot_scores.jsonl').exists() else rows(PRIOR/'generated/screen_scores.jsonl')
 base=[s for s in old if s['id']=='TB3'];g=[]
 for lang in ['en','fi']:
  source=[s for s in base if s['language']==lang]
  for i in range(16):
   s=copy.deepcopy(source[i%len(source)]);s.update(trial=990000000+(1000 if lang=='fi' else 0)+i,S2=66,b=90 if i%2 else 130,C6=20 if i%2 else 50,joint=True);s['hits']={k:True for k in THRESHOLDS};g.append(s)
 ss=[]
 for a in ['TB3',*ARMS[:2]]:
  for s in g:
   q=copy.deepcopy(s);q['id']=a;q['lag_counts']=[0]*64;q['lag_counts'][0]=30 if a=='TB3' else 5;q['lag_counts'][16]=36;q['lag_counts'][17]=66-q['lag_counts'][0]-36;q['E8']=q['lag_counts'][0]/66;q['bins']=[sum(q['lag_counts'][lo:hi]) for lo,hi in D.S.EDGES];ss.append(q)
 z=D.finalize(ss,'pilot',ARMS[:2]);assert z['status']=='PASS' and set(z['verdict'].values())=={'CANDIDATE'}
 for s in ss:
  if s['id']!='TB3':s['lag_counts'][0]=36;s['lag_counts'][16]=30;s['lag_counts'][17]=0;s['E8']=36/66;s['bins']=[sum(s['lag_counts'][lo:hi]) for lo,hi in D.S.EDGES]
 assert set(D.finalize(ss,'pilot',ARMS[:2])['verdict'].values())=={'NONE'}
 D.rehearse('FINALIZER_REHEARSAL.json',ss,'pilot',ARMS[:2])
 return ['full_candidate_export','full_none_export','all_production_selection_and_stop_branches']
def run():
 clock('Postseal before independent final audit');check=__import__('run');check.checkpins();out=[]
 auditor=load('direct283',PRIOR/'audit.py');counter=load('c283ind',ROOT/'results/canonical_saved_card_census_20261029/counters.py')
 for stage in ['development','screen','calibration','pilot']:
  if not (GEN/(stage+'_packets.jsonl')).exists():continue
  qs=rows(GEN/(stage+'_packets.jsonl'));ss=rows(GEN/(stage+'_scores.jsonl'));z=read(stage.upper()+'.json');tests={}
  for a,c in z['cells'].items():
   g=[s for s in ss if s['id']==a]
   for k in THRESHOLDS:assert sum(s['hits'][k] is True for s in g)==c['card']['structure'][k]['hits'][0]
   for i in range(5):assert sum(s['bins'][i] for s in g)==c['pooled_counts'][i] and sum(s['bin_opportunities'][i] for s in g)==c['pooled_opportunities'][i]
   # Audit a fixed one-EN/one-FI subset using a separate brute-force detector.
   for lang in ['en','fi']:
    q=next(q for q in qs if q['id']==a and q['language']==lang);h=auditor.direct_detect(q['S']);assert h==q['H'];sc=next(s for s in g if s['trial']==q['trial']);v=counter.structure_count(q['S'],h)
    for k in [*THRESHOLDS,'closure_status','triangle_failures','hits']:assert v[k]==sc[k]
   if a=='TB3':continue
   ref={s['trial']:s for s in ss if s['id']=='TB3'};diff=[F(sum(ref[s['trial']]['lag_counts'][:8]),ref[s['trial']]['S2'])-F(sum(s['lag_counts'][:8]),s['S2']) for s in g];good=sum(d>0 for d in diff);n=sum(d!=0 for d in diff);p=exacttail(good,n);t=z['paired_descriptive'][a];assert float(p)==t['p'] and good==t['positive'] and n==t['nonzero'];tests[a]=dict(exact_p=[p.numerator,p.denominator],n=n,positive=good)
  if stage=='pilot':
   # Protocol says retain271 floors: ceil(.1*32)=4, not screen's2.
   # Frozen flags() used2. All actual counts >=7, hence original and intended
   # checks both pass and NONE is unchanged. Keep original seal/output intact.
   required=math.ceil(.1*32);assert required==4
   policy={a:all(v['hits'][0]>=required for v in c['card']['structure'].values()) for a,c in z['cells'].items() if a!='TB3'};assert all(policy.values())
   p=[z['paired_descriptive'][a]['p'] for a in z['verdict']];order=sorted(range(len(p)),key=lambda i:p[i]);adj=[0]*len(p)
   for rank,i in enumerate(order):adj[i]=min(1,max((len(p)-j)*p[order[j]] for j in range(rank+1)))
   for i,a in enumerate(z['verdict']):assert adj[i]==z['paired_descriptive'][a]['Holm_p'] and z['verdict'][a]=='NONE'
  out.append(dict(stage=stage,packets=len(qs),independent_detector_packets=2*len(z['cells']),tests=tests))
 branches=rehearse();check.checkpins()
 save('INDEPENDENT_AUDIT.json',dict(status='PASS',stages=out,branches=branches,postseal_disclosure=dict(pilot_floor_implementation='Frozen flags helper used screen minimum2 at n32; inherited271 policy is4. Independent audit applies4; every actual arm floor >=7, so all intended floor checks pass and both NONE verdicts are unchanged. No frozen code/output/seal was rewritten.',baseline='Requested zero-chart equality with271 TC16 fails because RA12 uses TC8. True TC8 zero-chart equivalence passes8/8. This prevents describing the contrast as a chart-only intervention against TC16.',theory='Conditional toy recurrence only; no parameter-only real83 source probability identified.')))
 clock('Postseal independent final audit checkpoint')
if __name__=='__main__':run()
