"""Descriptive checks only, specified after main; no decision/model changes.

Also expose closure truncation when comparing with historical787 (cap69).
"""
from common868 import *
import statistics
clock('supplement_before')
out={}
for stage in ['pilot','main']:
 for screen in ['A','B']:
  for line in(G/(stage+'_'+screen)/'packets.jsonl').open():
   p=json.loads(line);row=p['row'];flat=sum(p['S'],[]);counts=collections.Counter(flat);other=[flat.count(c)for c in range(83)]
   assert other==[counts[c]for c in range(83)]
   chi=(83*sum(n*n for n in counts.values())-len(flat)**2)/len(flat)
   alternate=sum((n-len(flat)/83)**2/(len(flat)/83)for n in other);assert abs(chi-alternate)<1e-10
   z=out.setdefault(stage+'/'+p['arm'],dict(n=0,range=[83,-1],unique=[],chi=[],closures_capped69=[],exact_raw=[],mask49=0))
   z['n']+=1;z['range']=[min(z['range'][0],min(flat)),max(z['range'][1],max(flat))];z['unique'].append(len(counts));z['chi'].append(chi);z['closures_capped69'].append(min(69,row['closures']));z['exact_raw'].append(row['closures'])
   mask=[p['S'][0][t]==p['S'][1][t]for t in range(49)]
   z['mask49']+=mask==([True]*24+[False]*4+[True]*4+[False]*4+[True]*13)
for z in out.values():
 for f in ['unique','chi','closures_capped69','exact_raw']:
  v=z.pop(f);z[f]=dict(mean=statistics.mean(v),median=statistics.median(v),min=min(v),max=max(v))
write(D/'SUPPLEMENT.json',dict(scope='Post-main descriptive only; masked Eye flatness target unavailable from four allowed receipts. No fitted threshold or weights.',groups=out))
p=Path('/Users/vycdev/code/NoitaEyePuzzle/results/arc_family_20261031/generated/tables/main_tables.json');g=read(p)['groups']['I_ARC/all'];ref=read(D/'REFERENCE_I_ARC.json');ref['closures_scope']='Historical raw closure counter saturates at69; means/medians are min(raw,69), not uncensored means. Our SUPPLEMENT reports the same truncation separately.'
cc=g['CMm5_corner_full'];ref['corner_reference']=dict(n=len(cc),mean_gaps=[statistics.mean(r['gap_counts'][j]for r in cc)for j in range(11)],median_R=statistics.median(r['R']for r in cc),median_S2=statistics.median(r['S2']for r in cc),median_closures_capped69=statistics.median(r['closures']for r in cc),gap2_at_most5=sum(r['gap_counts'][0]<=5 for r in cc))
write(D/'REFERENCE_I_ARC.json',ref)
checkpoint('stage3_complete',screens=2,pilots_pass=2,main_cases_each=256,weights={'Unknown':0,'Context':0,'Letter-dependent':0})
