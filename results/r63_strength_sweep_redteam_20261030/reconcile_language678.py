import json,pathlib
D=pathlib.Path(__file__).resolve().parent;data=json.loads((D/'LANGUAGE_PAIRED.json').read_text());rows=[json.loads(x) for x in (D/'generated/main_own/rows.jsonl').open()];table={(x['trial'],x['id']):x for x in rows};ids=sorted({x['trial'] for x in rows});checks=0
for label,langs in data.items():
 pair,field=label.split(':');a,b=pair.split('-')
 for lang,entry in langs.items():
  x={'gains':[],'losses':[],'ties':[],'missing':[]};diffs=[]
  for t in ids:
   r,s=table[t,a],table[t,b]
   if lang!='all' and r['language']!=lang:continue
   def val(v):return v['hits'][field[6:]] if field.startswith('floor_') else v['occupancies'][int(field[3:])] if field.startswith('occ') else v[field]
   u,v=val(r),val(s);cat='missing' if u is None or v is None else 'gains' if u>v else 'losses' if u<v else 'ties';x[cat].append(t)
   if u is not None and v is not None:diffs.append(float(u)-float(v))
  assert all(x[k]==entry[k] for k in x)
  if x['missing']:assert entry['mean'] is None
  else:assert abs(sum(diffs)/len(diffs)-entry['mean'])<1e-12
  checks+=1
(D/'LANGUAGE_RECONCILE.json').write_text(json.dumps({'status':'PASS','contrasts_by_language':checks,'all_signed_trial_lists_match':True},indent=2)+'\n');print('matched',checks,'language-specific contrasts')
