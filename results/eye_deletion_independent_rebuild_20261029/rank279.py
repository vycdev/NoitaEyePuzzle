import json
from fractions import Fraction
from pathlib import Path
P=Path(__file__).resolve().parent;rows=json.loads((P/'generated/closed_sufficient.json').read_text())
def val(r):
 s=r['stats'];l=r['lag'];d={}; num=lambda x: float(Fraction(x)) if x is not None and x!='inf' else None
 d.update(flatness=num(s['all']['flat']),b=num(s['b']['flat']),bc=num(s['bc']['flat']),T_b=num(s['b']['transition_flat']),T_bc=num(s['bc']['transition_flat']),subset_bc=num(s['subset_bc']['flat']),subset_T_bc=num(s['subset_bc']['transition_flat']),EW_b=r['EW'],C6=num(r['C6']))
 for k in ['all','b','bc']:
  for z in ['characters','transitions']:d[z+'_'+k]=s[k][z]
 d.update(doubles=s['all']['doubles'],S2=l['S2'][0],E8=num(l['E8']),Lmax=l['Lmax'],N4=l['N4'],N8=l['N8'],RF=l['RF'][0]/l['RF'][1] if l['RF'][1] else None,RF_numerator=l['RF'][0],RF_denominator=l['RF'][1])
 for i in range(5):d['lag_count_'+str(i+1)]=l['counts'][i];d['lag_opportunity_'+str(i+1)]=l['opportunities'][i]
 for i,x in enumerate(l['marginals']):d['marginal_'+str(i+1)]=x if i==2 else num(x)
 return d
v=list(map(val,rows));out={}
for k in v[0]:
 if any(x[k] is None for x in v):continue
 out[k]=sorted([{'removed':rows[i]['removed'],'value':v[i][k],'change':v[i][k]-v[0][k],'absolute_change':abs(v[i][k]-v[0][k])} for i in range(1,10)],key=lambda z:(-z['absolute_change'],next(i for i in range(1,10) if rows[i]['removed']==z['removed'])))
(P/'RANKINGS.json').write_text(json.dumps(out,indent=2)+'\n')
print('ranking',len(out),'fields')
