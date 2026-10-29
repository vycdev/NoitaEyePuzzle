"""Post-seal additional direct detector audit; no model/decision changes."""
from common import *
import run
from physical import verify
import analysis as A

def direct_detect(S):
 cuts=[max([0]+[next((k for k,(a,b) in enumerate(zip(s,t)) if a!=b),min(len(s),len(t))) for t in S[:i]]) for i,s in enumerate(S)]
 hits=[]
 for i,x in enumerate(S):
  for j in range(i+1,len(S)):
   y=S[j]
   for off in range(1-len(x),len(y)):
    lo=max(cuts[i],cuts[j]-off,0,-off);hi=min(len(x),len(y)-off)
    for s in range(lo,hi-23):
     f={};g={};e=s;ident=0
     while e<hi:
      a,b=x[e],y[e+off]
      if (a in f and f[a]!=b) or (b in g and g[b]!=a):break
      f[a]=b;g[b]=a;ident+=a==b;e+=1
     if e-s<24 or e-s-len(f)<3 or 4*ident>e-s:continue
     if s>lo:
      a,b=x[s-1],y[s-1+off]
      if (a not in f or f[a]==b) and (b not in g or g[b]==a):continue
     hits.append(dict(i=i,j=j,start=s,end=e,other_start=s+off,other_end=e+off,offset=off,length=e-s,strength=e-s-len(f),distinct=len(f),literal_equalities=ident,arrows=[list(p) for p in sorted(f.items())]))
 return hits

def main():
 clock('Supplement before independent zero-passage audit');run.checkpins()
 qs=rows(GEN/'screen_packets.jsonl');subset=[]
 for a in ['TB3',*ARMS]:
  for l in ['en','fi']:subset += [q for q in qs if q['id']==a and q['language']==l][:2]
 C=load('counter271direct',ROOT/'results/canonical_saved_card_census_20261029/counters.py');checks=[]
 for q in subset:
  h=direct_detect(q['S']);assert h==q['H'],(q['id'],q['trial'],len(h),len(q['H']))
  z=C.structure_count(q['S'],h);s=A.score(q)
  for k in [*THRESHOLDS,'closure_status','triangle_failures','hits']:assert z[k]==s[k],(q['id'],k,z[k],s[k])
  checks.append(dict(id=q['id'],trial=q['trial'],passages=len(h),six_floor_hits=s['hits']))
 # Independently aggregate every saved count vector and verify each reported flag.
 ss=rows(GEN/'screen_scores.jsonl');screen=read('SCREEN.json');floor_counts={}
 for a in ['TB3',*ARMS]:
  group=[s for s in ss if s['id']==a];cell=screen['cells'][a]
  for k in THRESHOLDS:assert sum(s['hits'][k] is True for s in group)==cell['card']['structure'][k]['hits'][0]
  for k in range(5):
   count=sum(s['bins'][k] for s in group);op=sum(s['bin_opportunities'][k] for s in group)
   assert count==cell['pooled_counts'][k] and op==cell['pooled_opportunities'][k] and count/op==cell['pooled_rates'][k]
  if a!='TB3':
   f=screen['flags'][a]
   assert f['E8']==(statistics.median(s['E8'] for s in group)<screen['cells']['TB3']['E8']['median'])
   assert f['S2']==(min(s['S2'] for s in group)<=66<=max(s['S2'] for s in group))
   assert not all(f.values())
  floor_counts[a]={k:sum(s['hits'][k] is True for s in group) for k in THRESHOLDS}
 assert screen['advanced']==[]
 save('INDEPENDENT_AUDIT.json',dict(status='PASS',postseal=True,reason='All new mechanisms had zero detected canonical passages; independently verify detector absence and floor counts.',detector_packets=len(subset),checks=checks,all80_summary_counts_checked=True,floor_counts=floor_counts,limits='Additional validation after seal; no settings, output selection, thresholds, scientific code or verdict changed.'))
 run.checkpins();clock('Supplement independent audit checkpoint')
if __name__=='__main__':main()
