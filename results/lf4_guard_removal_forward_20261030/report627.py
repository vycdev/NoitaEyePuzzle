"""Canonical paired decision from serialized raw rows."""
import json, math, sys
from collections import defaultdict
from scipy.stats import binomtest

def decision(rows):
 pairs=defaultdict(dict)
 for r in rows:
  if r['arm'] in pairs[r['trial']]:raise ValueError('duplicate arm')
  pairs[r['trial']][r['arm']]=r
 if not pairs: return {'status':'EMPTY','n':0}
 if any(set(v)!={'NG','guard'} for v in pairs.values()):raise ValueError('missing arm')
 ng=[];guard=[]
 for i,p in sorted(pairs.items()):
  if p['NG']['language']!=p['guard']['language'] or p['NG']['book']!=p['guard']['book']:raise ValueError('unmatched pair')
  a,b=p['NG']['hits']['triangle'],p['guard']['hits']['triangle']
  if a and not b:ng.append(i)
  if b and not a:guard.append(i)
 n=len(pairs);d=len(ng)+len(guard);p=binomtest(len(ng),d,.5).pvalue if d else 1.
 effect=(len(ng)-len(guard))/n
 verdict=('GUARD_LOWERS_TRIANGLE' if effect>0 else 'GUARD_RAISES_TRIANGLE') if p<=.05 and effect else 'GUARD_EFFECT_UNRESOLVED'
 return {'status':verdict,'n':n,'ng_only':ng,'guard_only':guard,'effect':effect,'p':p,'ng_triangle':sum(v['NG']['hits']['triangle'] for v in pairs.values()),'guard_triangle':sum(v['guard']['hits']['triangle'] for v in pairs.values())}

def aggregate(rows):
 out={}
 for arm in ('NG','guard'):
  for lang in ('all','en','fi'):
   x=[r for r in rows if r['arm']==arm and (lang=='all' or r['language']==lang)]
   if not x:continue
   scalar=['structural_joint','legal_joint','historical_joint','structural_corner','legal_corner','doubles','S2','guards','selected_guards']
   out[arm+'_'+lang]={'n':len(x),**{k:sum(r[k] for r in x) for k in scalar},'E8_pooled':sum(sum(r['lag_counts'][:8]) for r in x)/sum(r['S2'] for r in x) if sum(r['S2'] for r in x) else None,'floors':{k:sum(r['hits'][k] for r in x) for k in x[0]['hits']},'bin_hits':[sum(r['bins_hits'][i] for r in x) for i in range(5)],'bin_opportunities':[sum(r['bins_opportunities'][i] for r in x) for i in range(5)],'S2_values':[r['S2'] for r in x]}
 return out

def render(rows):
 d=decision(rows);a=aggregate(rows)
 return {'decision':d,'aggregates':a},'# Paired results\n\n```json\n'+json.dumps({'decision':d,'aggregates':a},indent=2,sort_keys=True)+'\n```\n'
if __name__=='__main__':
 rows=[json.loads(x) for x in open(sys.argv[1])]; j,m=render(rows)
 open(sys.argv[2],'w').write(json.dumps(j,indent=2,sort_keys=True)+'\n');open(sys.argv[3],'w').write(m)
