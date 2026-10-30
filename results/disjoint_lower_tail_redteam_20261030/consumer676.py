"""Independent aggregate, anatomy, stratified paired bootstrap and Markdown consumer."""
import json,statistics,collections as C
import numpy as np
from rebuild676 import D,G,OLD,clock,save

def dist(v):
 n=len(v);return {'n':n,'histogram':dict(sorted(C.Counter(v).items())),'min':min(v) if n else None,'median':statistics.median(v) if n else None,'mean':statistics.mean(v) if n else None,'max':max(v) if n else None}
def summarise(rows):
 valid=[r for r in rows if r['status']=='OK'];counts={'denominator':len(rows),'valid':len(valid),'missing':sum(r['status']=='MISSING' for r in rows),'FAIL':sum(r['status']=='FAIL' for r in rows),'J5':sum(r['floors']['J5'] for r in valid),'F_le3':sum(r['F']<=3 for r in valid),'B_le47':sum(r['B']<=47 for r in valid),'posthoc_intersection':sum(r['A']>=81 and r['B']<=47 and r['F']<=3 for r in valid)}
 counts.update({k:dist([r[k] for r in valid]) for k in 'ABF'});counts['published_coordinates']={k:{'below':sum(r[k]<v for r in valid),'equal':sum(r[k]==v for r in valid),'above':sum(r[k]>v for r in valid)} for k,v in zip('ABF',[81,47,3])};return counts
def anatomy(rows):
 valid=[r for r in rows if r['status']=='OK'];out={}
 for label,subset in [('full',valid),('low_F',[r for r in valid if r['F']<=3])]:
  obj={'n':len(subset),'books':dict(C.Counter(str(r['book']['id']) for r in subset)),'passages':dist([r['floors']['passages'] for r in subset])}
  for key in ('canonical_windows','duplicate_records','window_pairs','shared_body_pairs','shared_body_overlapping','disjoint_pairs'):obj[key]=dist([r['geometry'][key] for r in subset])
  for key in ('opening_lengths','body_opening_max','window_lengths'):obj[key]=dist([v for r in subset for v in r['geometry'][key]])
  out[label]=obj
 return out
def aggregations(rows,design):
 allstudies={}
 for s,d in design.items():
  arms={}
  def strata(rs):return {'ALL':summarise(rs),'J5':summarise([r for r in rs if r['status']=='OK' and r['floors']['J5']])}
  for arm in d['arms']:
   rr=[r for r in rows if r['study']==s and r['id']==arm];z=strata(rr);z['language']={l:strata([r for r in rr if r['language']==l]) for l in ('en','fi')};z['book']={str(b):strata([r for r in rr if r.get('book',{}).get('id')==b]) for b in d['books']};z['anatomy']=anatomy(rr);arms[arm]=z
  allstudies[s]=arms
 return allstudies
def boot(rows,design):
 rng=np.random.default_rng(652000001);result={};N=2000
 for s,d in design.items():
  lookup={(r['trial'],r['id']):r for r in rows if r['study']==s};baseline=d['arms'][0];out={}
  for arm in d['arms'][1:]:
   trials=[t for t in d['trials'] if all((t,a) in lookup and lookup[t,a]['status']=='OK' for a in (baseline,arm))];groups={}
   for t in trials:
    r=lookup[t,baseline];groups.setdefault((r['language'],r['book']['id']),[]).append(t)
   modes={}
   for mode in ('ALL','J5'):
    metrics={}
    for metric in ('A','B','F','F_le3','B_le47','posthoc_intersection','J5'):
     def value(r):
      if metric in ('A','B','F'):return r[metric]
      if metric=='J5':return r['floors']['J5']
      if metric=='F_le3':return r['F']<=3
      if metric=='B_le47':return r['B']<=47
      return r['A']>=81 and r['B']<=47 and r['F']<=3
     nums=[0.,0.];dens=[0,0];sums=np.zeros((N,2));counts=np.zeros((N,2))
     for ts in groups.values():
      choices=rng.integers(0,len(ts),size=(N,len(ts)))
      for i,a in enumerate((baseline,arm)):
       eligible=np.array([mode=='ALL' or lookup[t,a]['floors']['J5'] for t in ts]);vals=np.array([value(lookup[t,a]) for t in ts],float)*eligible
       nums[i]+=float(vals.sum());dens[i]+=int(eligible.sum());sums[:,i]+=vals[choices].sum(axis=1);counts[:,i]+=eligible[choices].sum(axis=1)
     mask=(counts>0).all(axis=1);diff=sums[mask,1]/counts[mask,1]-sums[mask,0]/counts[mask,0]
     metrics[metric]={'arm_minus_base':nums[1]/dens[1]-nums[0]/dens[0] if all(dens) else None,'denominators':dens,'interval95':np.quantile(diff,[.025,.975]).tolist() if len(diff) else None,'undefined_bootstraps':N-len(diff)}
    modes[mode]=metrics
   out[arm+' minus '+baseline]={'blocks':len(trials),'missing_blocks':len(d['trials'])-len(trials),'fixed_strata':{f'{l}/{b}':len(ts) for (l,b),ts in groups.items()},'contrasts':modes}
  result[s]=out
 return {'seed':652000001,'repetitions':N,'method':'paired whole-block empirical bootstrap independently within each fixed language/book allocation; arm-specific J5 denominators recomputed per resample','studies':result}
def markdown(t):
 lines=['# Step652 descriptive lower-tail census','','Status: COMPLETE. No unknown readable text was sought.','','| Study | Arm | Valid / fixed N | F<=3 | B<=47 | J5 N | J5 F<=3 | J5 B<=47 |','|---|---|---:|---:|---:|---:|---:|---:|']
 for study,arms in t.items():
  for name,z in arms.items():
   a,j=z['ALL'],z['J5'];lines.append(f"| {study} | {name} | {a['valid']}/{a['denominator']} | {a['F_le3']} | {a['B_le47']} | {j['valid']} | {j['F_le3']} | {j['B_le47']} |")
 return '\n'.join(lines)+'\n'
def main():
 clock('independent_report_before');design=json.loads((D/'DESIGN.json').read_text());rows=sum((json.loads((G/f'rows_{s}.json').read_text()) for s in design),[]);t=aggregations(rows,design);b=boot(rows,design);old=json.loads((G/'census_report676/TABLES.json').read_text());oldb=json.loads((G/'census_report676/BOOTSTRAP.json').read_text())
 # JSON roundtrip normalizes integer histogram keys.
 t=json.loads(json.dumps(t));assert t==old and b==oldb
 for s in design:
  assert t[s]==json.loads((OLD/f'TABLES_{s}.json').read_text()) and b['studies'][s]==json.loads((OLD/f'CONTRASTS_{s}.json').read_text())
  joint={a:anatomy([r for r in rows if r['study']==s and r['id']==a and r['floors']['J5']]) for a in design[s]['arms']}
  assert json.loads(json.dumps(joint))==json.loads((OLD/f'ANATOMY_JOINT_{s}.json').read_text())
 assert markdown(t)==(G/'census_report676/TABLE.md').read_text()
 (G/'independent_tables.json').write_text(json.dumps(t,sort_keys=True,indent=2)+'\n');(G/'independent_boot.json').write_text(json.dumps(b,sort_keys=True,indent=2)+'\n');(G/'independent_table.md').write_text(markdown(t))
 save('REPORT_AUDIT.json',{'status':'PASS','all_distributions_strata_anatomy_joint_anatomy_bootstrap_fields_and_markdown':'equal','seed':652000001,'draws':2000,'rows':len(rows)});clock('independent_report_checkpoint')
if __name__=='__main__':main()
