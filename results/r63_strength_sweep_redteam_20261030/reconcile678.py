"""Separate raw-row consumer: multiplicity bootstrap and direct summary reconciliation."""
import collections,json,pathlib,random,statistics,time
import numpy as np
D=pathlib.Path(__file__).resolve().parent;P=D/'generated/main_own';start=time.monotonic()
rows=[json.loads(x) for x in (P/'rows.jsonl').open()]; own=json.loads((P/'summary.json').read_text())['summary'];pairs=json.loads((P/'pairs.json').read_text());table=(P/'table.md').read_text();by={(r['trial'],r['id']):r for r in rows};ts=sorted({r['trial'] for r in rows});arms=['K0']+[f'R_{i}_3' for i in range(3,9)];floors=['passages','extras','closures','noncommuting','triangle_agreements'];assert len(rows)==448 and len(by)==448 and len(ts)==64
# Independent resample engine. Count vectors and literal draws both retain all seven arms.
groups={}
for j,t in enumerate(ts):
 r=by[t,'K0'];key=(r['language'],str(r['book']['id']));groups.setdefault(key,[]).append(j)
a=random.Random(651900321);b=random.Random(651900321);counts=np.zeros((10000,64),dtype=np.int16);index=np.empty((10000,64),dtype=np.int16)
for n in range(10000):
 sample=[a.choice(g) for g in groups.values() for i in g];index[n]=sample
 for g in groups.values():
  for i in g:counts[n,b.choice(g)]+=1
 assert np.array_equal(np.bincount(index[n],minlength=64),counts[n])
def interval(x):
 v=sorted(x);return [float(v[int(.025*9999)]),float(v[int(.975*9999)])]
def val(r,f):
 if f.startswith('floor_'):return r['hits'][f[6:]]
 if f.startswith('occ'):return r['occupancies'][int(f[3:])]
 return r[f]
checks=0
for c in own['contrasts']:
 aa,bb,f=c['a'],c['b'],c['metric'];v=[(val(by[t,aa],f),val(by[t,bb],f)) for t in ts];cats={'gains':[],'losses':[],'ties':[],'missing':[]}
 for t,(x,y) in zip(ts,v):cats['missing' if x is None or y is None else 'gains' if x>y else 'losses' if x<y else 'ties'].append(t)
 assert cats==pairs[f'{aa}-{bb}:{f}']
 if cats['missing']:assert c['mean'] is None and c['bootstrap95'] is None;continue
 d=np.asarray([float(x)-float(y) for x,y in v]);sample_a=d[index].sum(axis=1)/64;sample_b=counts.dot(d)/64
 assert np.allclose(sample_a,sample_b,rtol=0,atol=1e-12);assert abs(float(sum(d)/64)-c['mean'])<1e-12
 assert np.allclose(interval(sample_b),c['bootstrap95'],rtol=0,atol=1e-12);checks+=10000
slopes=np.asarray([sum((k-5.5)*by[t,f'R_{k}_3']['S2'] for k in range(3,9))/17.5 for t in ts]);x=slopes[index].sum(axis=1)/64;y=counts.dot(slopes)/64;assert np.allclose(x,y,rtol=0,atol=1e-12);assert abs(sum(slopes)/64-own['slope']['mean_S2_per_k'])<1e-12 and np.allclose(interval(y),own['slope']['bootstrap95'],rtol=0,atol=1e-12);checks+=10000
# Independently calculate every arm field and reversal from raw rows.
def med(items):
 q=[x for x in items if x is not None];return statistics.median(q) if q else None
newarms={}
for lang in ('all','en','fi'):
 newarms[lang]={}
 for arm in arms:
  block=[r for r in rows if r['id']==arm and (lang=='all' or r['language']==lang)];s=collections.Counter(str(v) for r in block for v in r['support']['action_support']);m=collections.Counter(str(v) for r in block for v in r['support']['moved_sets'])
  v={'n':len(block),'floor_hits':{f:sum(r['hits'][f] for r in block) for f in floors},'J5':sum(r['joint'] for r in block),'C5':sum(r['C5'] for r in block),'doubles':sum(r['doubles'] for r in block),'S2':med(r['S2'] for r in block),'E8':med(r['E8'] for r in block),'undefined_E8':sum(r['E8'] is None for r in block),'occupancies':[med(r['occupancies'][i] for r in block) for i in range(5)],'undefined_occupancies':[sum(r['occupancies'][i] is None for r in block) for i in range(5)],'closures_UNKNOWN':sum(r['closure_status']=='UNKNOWN' for r in block),'J5_upper':sum(r['joint_upper'] for r in block),'C5_upper':sum(r['C5_upper'] for r in block),'action_support_counts':dict(s),'moved_set_counts':dict(m),'max_offsets':med(r['max_offsets'] for r in block)}
  assert v==own['arms'][lang][arm];newarms[lang][arm]=v
 for f in ['J5','C5','S2','E8']+[f'occ{i}' for i in range(5)]:
  vals=[newarms[lang][f'R_{k}_3']['occupancies'][int(f[3:])] if f.startswith('occ') else newarms[lang][f'R_{k}_3'][f] for k in range(3,9)]
  for i,r in enumerate(own['reversals'][lang][f]):assert r=={'from_k':i+3,'to_k':i+4,'difference':vals[i+1]-vals[i] if vals[i] is not None and vals[i+1] is not None else None}
assert own['strata']=={str(k):len(v) for k,v in groups.items()} and own['bootstrap_seed']==651900321 and own['bootstrap_replicates']==10000
lines=['| Language | Arm | Floor hits P/X/C/NC/T | J5 | C5 | S2 | E8 | Occupancy bins 1–4 / 5–8 / 9–16 / 17–32 / 33–64 |','|---|---|---|---:|---:|---:|---:|---|']
for lang in ('all','en','fi'):
 for arm in arms:
  v=newarms[lang][arm];line='| '+lang+' | '+arm+' | '+'/'.join(map(str,v['floor_hits'].values()))+' | '+str(v['J5'])+'/'+str(v['n'])+' | '+str(v['C5'])+'/'+str(v['n'])+' | '+str(v['S2'])+' | '+str(v['E8'])+' | '+' / '.join(map(str,v['occupancies']))+' |';lines.append(line)
assert '\n'.join(lines)+'\n'==table
out={'status':'PASS','seconds':time.monotonic()-start,'raw_rows':len(rows),'bootstrap_indices':640000,'paired_resampled_sufficient_statistics':checks,'numeric_differences':0,'markdown_byte_equal':True,'fields':'all arm summaries, contrasts, signed block identities, reversals, intervals and slope'};(D/'RECONCILE678.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
