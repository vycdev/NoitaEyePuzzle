#!/usr/bin/env python3
"""Independent ciphertext scalar, C6 and lag-marginal recount; no resampling."""
import collections,datetime,json,math
from fractions import Fraction as F
from pathlib import Path
D=Path('/Users/vycdev/code');out=Path(__file__).resolve().parent
roots=[('121_TB3',D/'NoitaEyePuzzle-lane2/results/tc_late_onset_20261029/generated','confirm','TB3','tc_late_onset|confirm|TB3|none'),('121_TB6',D/'NoitaEyePuzzle-lane2/results/tc_late_onset_20261029/generated','confirm','TB6','tc_late_onset|confirm|TB6|none'),('141_TB3',D/'NoitaEyePuzzle-lane4/results/tc_be3_redteam_20261029/generated','confirm','TB3','tc_be3_redteam|confirm|TB3|none'),('148_Q4',D/'NoitaEyePuzzle-lane2/results/marathon13_20261029/generated','screen','Q4','marathon13|screen|Q4|original'),('166_TB3',D/'NoitaEyePuzzle-lane6/results/tb3_fresh_shape_marginals_20261029/generated','main','TB3','tb3_fresh_shape_marginals|fresh|TB3|none'),('124_O3',D/'NoitaEyePuzzle-lane4/results/marathon12_20261029/generated','confirm','O3',None)]
def rows(path):
 with open(path) as f:
  for line in f: yield json.loads(line)
outputs={r['uid']:r for r in rows(D/'NoitaEyePuzzle/results/canonical_saved_card_census_20261029/generated/census_detector_output.jsonl')}
rescores={r['uid']:r for r in rows(D/'NoitaEyePuzzle/results/canonical_saved_card_census_20261029/generated/RESCORED.jsonl')}
def flat(seq,b):
 n=len(seq); h=collections.Counter(seq);return F(b*sum(v*v for v in h.values()),n)-n
def ranks(v):
 counts=collections.Counter(v);at=0;rank={}
 for x,n in sorted(counts.items()):rank[x]=F(2*at+n-1,2);at+=n
 return [rank[x] for x in v]
def calc(S,H):
 op=[24,24,24,5,9,5,20,20,20]; masks=[set(range(x)) for x in op];cm=[m.copy() for m in masks]
 for h in H:
  cm[h['i']].update(range(h['start'],h['end']));cm[h['j']].update(range(h['other_start'],h['other_end']))
 def seq(m):return [v for i,row in enumerate(S) for t,v in enumerate(row) if t not in m[i]]
 def pairs(m):return [(a,b) for i,row in enumerate(S) for t,(a,b) in enumerate(zip(row,row[1:])) if t not in m[i] and t+1 not in m[i]]
 e=collections.Counter(v for i,row in enumerate(S) if i%2==0 for v in row[op[i]:]);w=collections.Counter(v for i,row in enumerate(S) if i%2 for v in row[op[i]:]);er=ranks([e[x] for x in range(83)]);wr=ranks([w[x] for x in range(83)]);mu=F(41)
 num=sum((x-mu)*(y-mu) for x,y in zip(er,wr));den=math.sqrt(float(sum((x-mu)**2 for x in er)*sum((y-mu)**2 for y in wr)));rho=float(num)/den if den else None
 hs=[collections.Counter(row[o:]) for row,o in zip(S,op)];ns=[len(row)-o for row,o in zip(S,op)];N=sum(ns); c6=F(166,N)*sum((F(hs[i][v])-F(ns[i],83))*(F(hs[j][v])-F(ns[j],83)) for i in range(9) for j in range(i+1,9) for v in range(83))
 counts=[0]*64; opp=[0]*64
 for i in range(9):
  for j in range(i+1,9):
   a,b=S[i],S[j];n=min(len(a),len(b));d=0
   while d<n and a[d]==b[d]: d+=1
   if not 0<d<n:continue
   for k in range(1,min(65,n-d)):
    opp[k-1]+=1;counts[k-1]+=a[d+k]==b[d+k]
 edges=[(0,4),(4,8),(8,16),(16,32),(32,64)];cs=[sum(counts[a:b]) for a,b in edges];os=[sum(opp[a:b]) for a,b in edges];s=sum(cs[:4]);
 m=[None]*4
 if s and all(os[:4]):
  m[0]=F(cs[0],s);m[1]=F(cs[3],s);x=[2.5,6.5,12.5,24.5];wt=os[:4];ys=[math.log((cs[i]+.5)/os[i]) for i in range(4)]; sw=math.fsum(wt);xm=math.fsum(a*b for a,b in zip(wt,x))/sw;ym=math.fsum(a*b for a,b in zip(wt,ys))/sw
  m[2]=math.fsum(w*(xx-xm)*(y-ym) for w,xx,y in zip(wt,x,ys))/math.fsum(w*(xx-xm)**2 for w,xx in zip(wt,x))
  if sum(cs[1:4]) and sum(cs[1:3]):
   early=F(cs[0],os[0])/F(sum(cs[1:4]),sum(os[1:4]));flat_=F(cs[3],os[3])/F(sum(cs[1:3]),sum(os[1:3]));m[3]=early/flat_ if flat_ else (math.inf if early else None)
 return {'flatness':flat([v for row in S for v in row],83),'b':flat(seq(masks),83),'bc':flat(seq(cm),83),'T_b':flat(pairs(masks),6806),'T_bc':flat(pairs(cm),6806),'EW_b':rho,'C6':c6,'S2':s,'E8':F(sum(cs[:2]),s) if s else None,'marginals':m,'counts':cs,'opportunities':os}
def convert(x):
 if isinstance(x,F):return str(x)
 if isinstance(x,list):return [convert(v) for v in x]
 return x
comp=collections.Counter();errors=[];maximum=collections.defaultdict(float);nrows=0
with (out/'generated/scalars.jsonl').open('w') as fw:
 for name,root,phase,arm,cohort in roots:
  score={(s['id'],s['trial'],s.get('control')):s for s in rows(root/(phase+'_scores.jsonl'))}
  for p in rows(root/(phase+'_packets.jsonl')):
   if p['id']!=arm or (name=='148_Q4' and p.get('control') is not False):continue
   uid=cohort+'|'+str(p['trial']) if cohort else None
   H=outputs[uid]['H'] if uid else p['H'];r=calc(p['S'],H);old=rescores[uid] if uid else score[(arm,p['trial'],p.get('control'))];nrows+=1
   for k in ('flatness','b','bc','T_b','T_bc','EW_b','C6','S2','E8'):
    a=r[k];b=old[k]
    if a is None or b is None:
     if a!=b: errors.append([name,p['trial'],k,str(a),b])
    else:
     diff=abs(float(a)-b);maximum[k]=max(maximum[k],diff);comp[k+'_exact_float' if float(a)==b else k+'_different_float']+=1
     if diff>1e-9:errors.append([name,p['trial'],k,str(a),b])
   if uid:
    for i,(a,b) in enumerate(zip(r['marginals'],old['marginals'])):
     if a is None or b is None:
      if a!=b:errors.append([name,p['trial'],'marginal'+str(i),str(a),b])
     elif math.isinf(float(a)) and math.isinf(float(b)):comp['marginal_inf']+=1
     else:
      diff=abs(float(a)-b);maximum['marginal'+str(i)]=max(maximum['marginal'+str(i)],diff);comp['marginal'+str(i)+('_exact_float' if float(a)==b else '_different_float')]+=1
      if diff>1e-9:errors.append([name,p['trial'],'marginal'+str(i),str(a),b])
   fw.write(json.dumps({'cohort':name,'trial':p['trial'],'values':{k:convert(v) for k,v in r.items()}},allow_nan=False)+'\n')
result={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'rows':nrows,'comparisons':dict(comp),'maximum_absolute_differences':dict(maximum),'discrepancies_over_1e-9':errors,'note':'Tolerance only flags diagnostics; exact binary64 differences are counted separately. O3 uses original saved H, not a fresh detector enumeration.'}
(out/'SCALAR_AUDIT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'rows':nrows,'comparisons':dict(comp),'max':dict(maximum),'errors':len(errors)}))
