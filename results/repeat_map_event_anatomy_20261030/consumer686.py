"""Serialized consumer; fixed within-language/book whole-block bootstrap."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):os.environ[k]='1'
import json,collections,math,pathlib,numpy as np
ORDER=('K0','R_6_3','R_8_0','R_6_2','R_4_3'); SCOPES=('all','en','fi')
FEATURES=('R','J','M','S2','E8','early_occupancy','next_occupancy','occupancy_difference','passages_margin','extras_margin','closures_margin','noncommuting_margin','triangle_margin','Lmax')
def q(v,p):
 v=sorted(v)
 return v[max(0,math.ceil(p*len(v))-1)] if v else None
def prepare(rows, expected=None):
 ids=set();blocks={}
 for r in rows:
  key=(r['trial'],r['arm']);assert key not in ids,('duplicate',key);ids.add(key)
  b=(r['language'],r['book']);assert r['trial'] not in blocks or blocks[r['trial']]==b,('source conflict',key);blocks[r['trial']]=b
  assert r['arm'] in ORDER and r['language'] in ('en','fi')
 if expected is not None: assert ids==set(expected), ("allocation mismatch", sorted(set(expected)-ids)[:5], sorted(ids-set(expected))[:5])
 return ids,blocks
def summarize(rows,replicates=2000,seed=6862026,expected=None):
 ids,blocks=prepare(rows,expected);trials=sorted(blocks);index={t:i for i,t in enumerate(trials)};rng=np.random.default_rng(seed);weights=np.zeros((replicates,len(trials)),dtype=np.uint16)
 strata=collections.defaultdict(list)
 for t,b in blocks.items():strata[b].append(index[t])
 for indices in sorted(strata.values(),key=lambda x:x[0]):
  idx=np.array(sorted(indices)); picks=rng.integers(0,len(idx),size=(replicates,len(idx)))
  for z in range(replicates):weights[z,idx]=np.bincount(picks[z],minlength=len(idx))
 out={'seed':seed,'resamples':replicates,'blocks':len(trials),'strata':{str(k):len(v) for k,v in sorted(strata.items())},'tables':{},'event_ids':sorted([list((r['trial'],r['arm'])) for r in rows if r['E']])}
 def bootmedian(group,feature):
  data=sorted(((r[feature],index[r['trial']]) for r in group if r[feature] is not None))
  if not data:return np.full(replicates,np.nan)
  values=np.array([x[0] for x in data]);w=weights[:,[x[1] for x in data]];cs=np.cumsum(w,axis=1);n=cs[:,-1];ix=np.argmax(cs>=((n+1)//2)[:,None],axis=1);result=values[ix].astype(float);result[n==0]=np.nan;return result
 for arm in ORDER:
  for scope in SCOPES:
   scope_rows=[r for r in rows if r['arm']==arm and (scope=='all' or r['language']==scope)]
   selected=[[r for r in scope_rows if r['C'] and r['E']],[r for r in scope_rows if r['C'] and not r['E']]];record={'all_carriers':len(scope_rows),'groups':{},'differences':{}}
   for label,g in zip(('E','non_E_C'),selected):
    rec={'n':len(g),'features':{}}
    for f in FEATURES:
     vals=[r[f] for r in g if r[f] is not None];rec['features'][f]={'defined':len(vals),'undefined':len(g)-len(vals),'median':q(vals,.5),'central95':[q(vals,.025),q(vals,.975)]}
    record['groups'][label]=rec
   for f in FEATURES:
    x=record['groups']['E']['features'][f]['median'];y=record['groups']['non_E_C']['features'][f]['median'];a=bootmedian(selected[0],f);b=bootmedian(selected[1],f);diff=a-b;valid=diff[np.isfinite(diff)].tolist()
    record['differences'][f]={'median_difference':x-y if x is not None and y is not None else None,'bootstrap_central95':[q(valid,.025),q(valid,.975)],'undefined_resamples':replicates-len(valid)}
   out['tables'][arm+'/'+scope]=record
 return out
def render(z):
 out=['# Selected-group descriptive summaries','', '| Arm | Scope | E | Other corners | E8 median E / other | S2 median E / other |','|---|---|---:|---:|---:|---:|']
 for a in ORDER:
  for s in SCOPES:
   v=z['tables'][a+'/'+s];e=v['groups']['E'];n=v['groups']['non_E_C'];out.append(f"| {a} | {s} | {e['n']} | {n['n']} | {e['features']['E8']['median']} / {n['features']['E8']['median']} | {e['features']['S2']['median']} / {n['features']['S2']['median']} |")
 return '\n'.join(out)+'\n'
def write(rows,path,replicates=2000,expected=None):
 path=pathlib.Path(path);path.mkdir(parents=True,exist_ok=True);z=summarize(rows,replicates,expected=expected);(path/'SUMMARY.json').write_text(json.dumps(z,sort_keys=True,indent=2,allow_nan=False)+'\n');(path/'TABLES.md').write_text(render(z));return z
