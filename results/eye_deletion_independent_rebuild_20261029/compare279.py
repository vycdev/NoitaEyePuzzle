import json,math,sys
from fractions import Fraction
from pathlib import Path
import pipeline279 as p
P=Path(__file__).resolve().parent; H=Path('/Users/vycdev/code/NoitaEyePuzzle-lane11/results/eye_leave_one_message_out_20261029')
a=json.loads((P/'generated/closed_sufficient.json').read_text());tables=json.loads((H/'TABLES.json').read_text());masks=json.loads((H/'MASKS.json').read_text());passages=json.loads((H/'PASSAGES.json').read_text());rankings=json.loads((H/'RANKINGS.json').read_text()); fixed=json.loads((H/'generated/fixed_mask_ten_sets.json').read_text())
issues=[];differences=[];checks=0

def cmp(path,x,y,nonlinear=False):
 global checks
 checks+=1
 if isinstance(x,(int,float)) and not isinstance(x,bool) and isinstance(y,(int,float)):
  delta=float(x)-float(y)
  if delta: differences.append({'field':path,'independent':x,'historical':y,'difference':delta})
  if not math.isclose(float(x),float(y),abs_tol=1e-12 if nonlinear else 5e-12,rel_tol=1e-12):issues.append([path,x,y])
 elif x!=y:issues.append([path,x,y])
def number(x):
 if x is None:return None
 if x=='inf':return math.inf
 return float(Fraction(x))
def vals(row):
 s=row['stats'];l=row['lag'];v={'flatness':number(s['all']['flat']),'b':number(s['b']['flat']),'bc':number(s['bc']['flat']),'T_b':number(s['b']['transition_flat']),'T_bc':number(s['bc']['transition_flat']),'EW_b':row['EW'],'C6':number(row['C6']),'doubles':s['all']['doubles']}
 for k in ('all','b','bc'):
  for field in ('characters','transitions'):v[field+'_'+k]=s[k][field]
 v.update(subset_bc=number(s['subset_bc']['flat']),subset_T_bc=number(s['subset_bc']['transition_flat']),subset_characters_bc=s['subset_bc']['characters'],subset_transitions_bc=s['subset_bc']['transitions'])
 v.update(S2=l['S2'][0],E8=number(l['E8']),Lmax=l['Lmax'],N4=l['N4'],N8=l['N8'],RF=(l['RF'][0]/l['RF'][1] if l['RF'][1] else None),RF_numerator=l['RF'][0],RF_denominator=l['RF'][1])
 for i in range(5):v['lag_count_'+str(i+1)]=l['counts'][i];v['lag_opportunity_'+str(i+1)]=l['opportunities'][i]
 for i,x in enumerate(l['marginals']):v['marginal_'+str(i+1)]=x if i==2 else number(x)
 return v
V=[vals(x) for x in a]
for i,(r,h,m) in enumerate(zip(a,tables,masks)):
 sel=r['removed'] or 'full';cmp(sel+'.selector',sel,h['selector']); v=V[i]
 for k,y in h['primary'].items():cmp(sel+'.'+k,v[k],y,k=='EW_b')
 for k in ('subset_bc','subset_T_bc','subset_characters_bc','subset_transitions_bc'):cmp(sel+'.'+k,v[k],h[k])
 for k in ('S2','E8','Lmax','N4','N8','RF','RF_numerator','RF_denominator'):cmp(sel+'.'+k,v[k],h['lag'][k])
 for k in ('counts','opportunities'):cmp(sel+'.'+k,r['lag'][k],h['lag'][k])
 for n,y in enumerate(h['lag']['marginals']):cmp(sel+'.marginal_'+str(n+1),v['marginal_'+str(n+1)],y,n==2)
 for k,j in [('bc','primary_mask'),('subset_bc','subset_mask')]:cmp(sel+'.'+j,r['masks'][k],m[j])
 cmp(sel+'.cuts',r['cuts'],m['prefix_cuts'])
 for kind,key in [('induced','induced'),('passages','detector')]:
  own=[(q['i'],q['j'],q['start'],q['other_start'],q['length']) for q in r[kind]]
  hist=[(q['i'],q['j'],q['start'],q['other_start'],q['length']) for q in fixed[i][key]]
  cmp(sel+'.'+kind,own,hist)
passage_audit=[]
for row,h in zip(a,fixed):
 sel=row['removed'] or 'full'
 for own,old in zip(row['lag']['pairs'],h['lag']['pairs']):
  i,j,d,bits=own
  cmp(sel+'.pair.'+str(i)+'/'+str(j)+'.first_mismatch',d,old['first_mismatch'])
  cmp(sel+'.pair.'+str(i)+'/'+str(j)+'.vector',bits,old['vector'])
 for kind,key in [('induced','induced'),('passages','detector')]:
  def ident(q):return (q['i'],q['j'],q['start'],q['other_start'],q['length'],q['offset'])
  own={ident(q):q for q in row[kind]}; old={ident(q):q for q in h[key]}
  extra=sorted(set(own)-set(old));missing=sorted(set(old)-set(own));different=[]
  for ident0 in sorted(set(own)&set(old)):
   if own[ident0]['arrows']!=old[ident0]['arrows']:different.append(ident0)
  passage_audit.append({'selector':sel,'catalogue':kind,'extra':extra,'missing':missing,'different_witnesses':different})
  if extra or missing or different:issues.append([sel,kind,'passage mismatch',extra,missing,different])
for q,z in zip(a[0]['passages'],passages):
 for key in ['i','j','start','other_start','length','offset','arrows']:cmp('passage.'+z['id']+'.'+key,q[key],z[key])
for k,rr in rankings.items():
 if k not in V[0]:issues.append(['ranking missing field',k]);continue
 # Compare ordering, and each displayed value and change.
 calc=sorted(range(1,10),key=lambda i:(-abs(V[i][k]-V[0][k]),i))
 cmp('ranking.'+k+'.order',[a[i]['removed'] for i in calc],[x['removed'] for x in rr])
 for i,z in zip(calc,rr):
  cmp('ranking.'+k+'.'+z['removed']+'.value',V[i][k],z['value'],k in ('EW_b','marginal_3'))
  cmp('ranking.'+k+'.'+z['removed']+'.change',V[i][k]-V[0][k],z['change'],k in ('EW_b','marginal_3'))
report={'status':'PASS' if not issues else 'DISCREPANCY','checks':checks,'different':len(issues),'issues':issues,'nonzero_float_differences':differences,'historical_passages':len(passages),'independent_passages':len(a[0]['passages']),'passage_audit':passage_audit}
(P/'COMPARISON.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
(P/'TABLES.md').write_text(p.render(a))
print(json.dumps({'status':report['status'],'checks':checks,'different':len(issues),'float_differences':len(differences),'issues':issues[:10]}))
