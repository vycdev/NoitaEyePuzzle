#!/usr/bin/env python3
import json,collections,math,datetime,hashlib
from pathlib import Path
P=Path(__file__).resolve().parent
I=json.loads(Path('/Users/vycdev/code/NoitaEyePuzzle-lane13/results/continuous_directional_score_capability_20261029/INPUTS.json').read_text())
co=list(I['counts']); records={}
for l in open(I['cache']['path']):
 x=json.loads(l)
 if x.get('cohort') in co: records[(x['cohort'],x['trial'])]=x
paths=[I['sources'][i]['path'] for i in range(5)]
# Cohort mapping is explicit, independent of packet contents.
mapping=['tc_late_onset|confirm|TB3|none','tc_be3_redteam|confirm|TB3|none','tb3_fresh_shape_marginals|fresh|TB3|none','marathon13|screen|Q4|original','aux155|O3']
packets={}; duplicates=[]
for path,c in zip(paths,mapping):
 for line in open(path):
  x=json.loads(line); k=(c,x.get('trial'))
  if k not in records: continue
  # Q4 source has other controls under the same trial; identify original explicitly.
  if x.get('id') != ('Q4' if c.startswith('marathon13') else 'O3' if c=='aux155|O3' else 'TB3'): continue
  if c.startswith('marathon13') and x.get('control') is not False: continue
  if k in packets: duplicates.append(k)
  packets[k]=x
print('packet matches',len(packets),'missing',len(set(records)-set(packets)),'duplicates',len(duplicates))
print('missing by cohort',collections.Counter(k[0] for k in set(records)-set(packets)))
selected=[]
for c in mapping:
 for lang in ('en','fi'):
  rr=sorted((k for k,v in records.items() if k[0]==c and v['language']==lang),key=lambda k:k[1])[:8]
  selected.extend(rr)
openings=(24,24,24,5,9,5,20,20,20)
def recount(seq):
 arr=[s[n:] for s,n in zip(seq,openings)];n=sum(map(len,arr)); counts=[collections.Counter(s) for s in arr]; total=sum(counts,collections.Counter()); b=83*sum(v*v for v in total.values())/n-n
 c6=83/n*sum(2*sum((counts[i][a]-len(arr[i])/83)*(counts[j][a]-len(arr[j])/83) for a in range(83)) for i in range(9) for j in range(i+1,9))
 hits=[0]*64; opp=[0]*64
 for i in range(9):
  for j in range(i+1,9):
   a,b_=seq[i],seq[j];lim=min(len(a),len(b_));d=0
   while d<lim and a[d]==b_[d]: d+=1
   if d==0 or d==lim: continue
   for lag in range(1,65):
    if d+lag<lim:
     opp[lag-1]+=1; hits[lag-1]+=a[d+lag]==b_[d+lag]
 bins=[sum(hits[l:r]) for l,r in [(0,4),(4,8),(8,16),(16,32),(32,64)]]; s2=sum(bins[:4]);e8=sum(bins[:2])/s2 if s2 else None
 return [b,s2,c6,e8],hits,opp,bins
out=[]
for k in selected:
 if k not in packets: continue
 r=records[k]; calc,hits,opp,bins=recount(packets[k]['S']);expected=[r[z] for z in ('b','S2','C6','E8')]
 diffs=[abs(a-b) if a is not None and b is not None else (0 if a==b else None) for a,b in zip(calc,expected)]
 out.append({'cohort':k[0],'trial':k[1],'language':r['language'],'values':calc,'differences':diffs,'hits':hits,'opportunities':opp,'bins':bins,'counts_match':bins==r['counts'] and [sum(opp[l:r]) for l,r in [(0,4),(4,8),(8,16),(16,32),(32,64)]]==r['bin_opportunities'] and ('lag_counts' not in r or (hits==r['lag_counts'] and opp==r['opportunities']))})
print('recount',len(out),'maxdiff',max(d for r in out for d in r['differences'] if d is not None),'counts match',sum(r['counts_match'] for r in out))
(P/'generated'/'RECOUNT_INDEPENDENT.json').write_text(json.dumps({'matched_packets':len(packets),'missing_packets':len(set(records)-set(packets)),'duplicates':len(duplicates),'recounts':out},indent=2)+'\n')
