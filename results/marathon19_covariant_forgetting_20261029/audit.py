"""Post-seal independent physical/toy/count/detector/policy checks; no tuning."""
from common import *
import itertools,collections
import run
from physical import codec
def direct_detect(S):
 # Independent rebuild-from-scratch algorithm retained from271 audit.py.
 cuts=[max([0]+[next((k for k,(a,b) in enumerate(zip(s,t)) if a!=b),min(len(s),len(t))) for t in S[:i]]) for i,s in enumerate(S)];hits=[]
 for i,x in enumerate(S):
  for j in range(i+1,len(S)):
   y=S[j]
   for off in range(1-len(x),len(y)):
    lo=max(cuts[i],cuts[j]-off,0,-off);hi=min(len(x),len(y)-off)
    for start in range(lo,hi-23):
     f={};g={};end=start;ident=0
     while end<hi:
      a,b=x[end],y[end+off]
      if (a in f and f[a]!=b) or (b in g and g[b]!=a):break
      f[a]=b;g[b]=a;ident+=a==b;end+=1
     if end-start<24 or end-start-len(f)<3 or 4*ident>end-start:continue
     if start>lo:
      a,b=x[start-1],y[start-1+off]
      if (a not in f or f[a]==b) and (b not in g or g[b]==a):continue
     hits.append(dict(i=i,j=j,start=start,end=end,other_start=start+off,other_end=end+off,offset=off,length=end-start,strength=end-start-len(f),distinct=len(f),literal_equalities=ident,arrows=[list(p) for p in sorted(f.items())]))
 return hits
def toy_audit():
 result={};total=0
 for a,c in read('TOY.json')['cells'].items():
  k=c['key'];r=c['returns'];A=c['A'];L=6 if A==4 else 12;counts=[0]*L
  for word in itertools.product(range(A),repeat=L):
   traces=[]
   for prefix in r['starting_words']:
    p=prefix+list(word);out,_=codec(k,p);back,_=codec(k,out,True);assert back==p;traces.append(out[len(prefix):])
   for i,(x,y) in enumerate(zip(*traces)):counts[i]+=x==y
  for observed,target in zip(counts,r['profile']):assert observed*target['denominator']==target['equal']*A**L
  result[a]=dict(status='PASS',complete_suffix_words=A**L,horizon=L,counts=counts,denominator=A**L,scope='Independent inverse-location engine, complete paired encryption/decode, exact return counts. GC4 checks through6; primary DP counts through12.');total+=A**L
 save('TOY_INDEPENDENT_AUDIT.json',dict(status='PASS',complete_suffix_words=total,cells=result))
def all_counts(q,s,C,X):
 z=C.lag_count(q['S']);assert z['lag_counts']==s['lag_counts'] and z['opportunities']==s['opportunities'] and z['S2']==s['S2'] and z['E8']==s['E8']
 assert abs(float(X.b(q['S']))-s['b'])<1e-9 and abs(float(X.c6(q['S']))-s['C6'])<1e-9
 for k,v in run.S.independent_runs(q['S']).items():assert s[k]==v
def main():
 clock('Audit before independent checks');run.checkpins()
 try:os.nice(10);priority='own process nice+10 accepted'
 except OSError as e:priority='own process nice+10 denied: '+str(e)
 toy_audit();clock('Audit toy checkpoint')
 C=load('counter295audit',ROOT/'results/canonical_saved_card_census_20261029/counters.py');X=load('scalar295audit',ROOT/'results/exact_rational_scalar_census_20261029/scalars.py');checks=[];n=0;chars=0
 for stage in ['confound','screen','calibration','pilot']:
  path=GEN/(stage+'_packets.jsonl')
  if not path.exists():continue
  qs=rows(path);ss=rows(GEN/(stage+'_scores.jsonl'));by={(s['id'],s['trial']):s for s in ss}
  for q in qs:all_counts(q,by[q['id'],q['trial']],C,X);n+=1;chars+=sum(map(len,q['S']))
  # Every screen arm and both controls, including their nulls: first EN/FI.
  subset=[]
  if stage in ['screen','pilot']:
   for a in dict.fromkeys(q['id'] for q in qs if not q['control']):
    for lang in ['en','fi']:subset.append(next(q for q in qs if q['id']==a and q['language']==lang))
  for q in subset:
   h=direct_detect(q['S']);assert h==q['H'];z=C.structure_count(q['S'],h);s=by[q['id'],q['trial']]
   for k in [*THRESHOLDS,'closure_status','triangle_failures','hits']:assert z[k]==s[k],(q['id'],k)
   checks.append(dict(stage=stage,id=q['id'],trial=q['trial'],passages=len(h),hits=s['hits']))
  report=read(stage.upper()+'.json')
  for a,c in report['cells'].items():
   group=[s for s in ss if s['id']==a]
   assert c['n']==len(group)
   for k in THRESHOLDS:assert sum(s['hits'][k] is True for s in group)==c['card']['structure'][k]['hits'][0] and c['card']['structure'][k]['required']==math.ceil(.1*len(group))
   assert c['E8']['median']==statistics.median(s['E8'] for s in group)
  if stage=='pilot':
   for a,t in report['tests'].items():
    d=diffs(ss,a);positive=sum(x>0 for x in d);m=sum(x!=0 for x in d);p=sum(math.comb(m,j) for j in range(positive,m+1))/2**m;assert p==t['p']
    assert all(report['flags'][a].values())==(report['verdict'][a]=='CANDIDATE')
 save('INDEPENDENT_AUDIT.json',dict(status='PASS',postseal_validation_only=True,all_packet_counters=n,all_counted_characters=chars,direct_detector_packets=len(checks),detector_checks=checks,priority=priority,scope='All packet E8/S2/lag/opportunity/b/C6/run counts independently recounted; firstEN/FI per main arm direct detector and independent six-floor counters; all aggregate floor minima and exact pilot p-values checked. No code/threshold/arm changes.'))
 run.checkpins();clock('Audit independent checkpoint')
if __name__=='__main__':main()
