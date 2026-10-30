import json,pathlib
D=pathlib.Path(__file__).resolve().parent;G=D/'generated/main_own';rows=[json.loads(x) for x in (G/'rows.jsonl').open()];pairs=json.loads((G/'pairs.json').read_text());language={r['trial']:r['language'] for r in rows};lookup={(r['trial'],r['id']):r for r in rows}
def value(r,f):
 return r['hits'][f[6:]] if f.startswith('floor_') else r['occupancies'][int(f[3:])] if f.startswith('occ') else r[f]
out={}
for key,parts in pairs.items():
 ab,f=key.split(':');a,b=ab.split('-');out[key]={}
 for lang in ('all','en','fi'):
  groups={category:[t for t in ids if lang=='all' or language[t]==lang] for category,ids in parts.items()};ts=groups['gains']+groups['losses']+groups['ties'];delta=sum(float(value(lookup[t,a],f))-float(value(lookup[t,b],f)) for t in ts);groups['mean']=None if groups['missing'] else delta/len(ts);out[key][lang]=groups
(D/'LANGUAGE_PAIRED.json').write_text(json.dumps(out,sort_keys=True,separators=(',',':'))+'\n')
