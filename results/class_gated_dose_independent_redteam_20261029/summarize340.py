#!/usr/bin/env python3
"""Additional group-stratified, mask and physical witness reporting."""
import json,math
from collections import Counter
import runner340 as R, measure340 as M,returns340 as T

def interval(k,n):
 if not n:return None
 z=1.959963984540054;p=k/n;den=1+z*z/n;center=(p+z*z/(2*n))/den;half=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
 return [max(0,center-half),min(1,center+half)]
def summarize(dest,ids):
 rows=R.load(dest/'packets.jsonl',ids); scores=[json.loads(s) for s in (dest/'scores.jsonl').read_text().splitlines()];out={}
 for arm in [x+y for x in R.ARMS for y in ('','_NULL')]:
  ss=[s for s in scores if s['id']==arm];rr=[q for q in rows if q['id']==arm];strata={}
  for language in ('en','fi'):
   z=[x for x in ss if x['language']==language];k=sum(x['run13'] for x in z);strata[language]={'groups':len(z),'run_groups':k,'wilson95':interval(k,len(z))}
  k=sum(x['run13'] for x in ss);masks=[{'trial':q['trial'],'pairs':T.count(q['S'])['masks']} for q in rr];out[arm]={'run_groups':k,'groups':len(ss),'wilson95':interval(k,len(ss)),'language_strata':strata,'all_d24_mask_pairs':masks,'mask_groups_any_pair':sum(bool(x['pairs']) for x in masks)}
 states=json.loads((dest/'states.json').read_text());w=[]
 for s in states:
  ticks=s['ticks'];on=[t for t in ticks if s['start']<=t['t']<s['end']];first=next((t['t'] for t in ticks if t['support']),None)
  cancellations=[t['t'] for a,t in zip(ticks,ticks[1:]) if a['support']>0 and t['support']==0]
  w.append({'id':s['id'],'trial':s['trial'],'i':s['i'],'j':s['j'],'start':s['start'],'end':s['end'],'length':s['length'],'first_prior_deck_discrepancy':first,'onset_support':on[0]['support'],'supports':sorted(set(t['support'] for t in on)),'all_plaintext_agree':all(t['left_a']==t['right_a'] for t in on),'all_decks_equal':all(t['support']==0 for t in on),'cancellations_before_or_during':cancellations})
 R.write(dest/'summary.json',{'cells':out,'witnesses':w,'interval':'Wilson 95% per group, descriptive only; small n, conditional on sampled source/key law'})
if __name__=='__main__':
 import sys
 d=R.G/sys.argv[1];ids=R.balanced(int(sys.argv[2]),int(sys.argv[3]));summarize(d,ids)
