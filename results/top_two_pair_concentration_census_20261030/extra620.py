import census620 as c
import json,collections
c.clock('stratified_contrasts_before')
rows=c.loadlines(c.G/'rows.jsonl');out={}
for lang in ('all','en','fi'):
 for st in ('all','0','1–44','45–95','>95'):
  a=[r for r in rows if (lang=='all' or r['language']==lang)]
  by=collections.defaultdict(dict)
  for r in a:by[r['trial']][r['id']]=r
  chosen=[v for v in by.values() if len(v)==2 and (st=='all' or all(x['stratum']==st for x in v.values())) and all(x['S2'] for x in v.values())]
  out[lang+'/'+st]=c.contrasts([r for v in chosen for r in v.values()],2000) if chosen else {'n_complete_pairs':0,'contrasts':None}
c.save(c.P/'PAIRED_STRATA.json',out)
assert c.tables(rows)==json.loads((c.P/'TABLES.json').read_text())
io=json.load(open(c.G/'regeneration/packets.jsonl.IO.json')); manifest=json.load(open(c.P/'GENERATOR_INPUTS.json')); pins={str((c.ROOT/x['path']).resolve()):x for x in manifest['files']};aud=[]
for item in io:
 if item in pins:
  actual=c.sha(c.pathlib.Path(item));assert actual['sha256']==pins[item]['sha256'] and actual['bytes']==pins[item]['bytes'];aud.append({'path':item,**actual})
 elif item.startswith(str(c.P)+'/'):pass
 else:raise ValueError('un-pinned generator read '+item)
c.save(c.P/'GENERATOR_AUDIT.json',{'status':'PASS','pinned_reads':aud,'own_worker_and_jobs_excluded':True})
files=[]
for path in sorted(c.G.rglob('*')):
 if path.is_file():files.append({'path':str(path.relative_to(c.ROOT)),**c.sha(path)})
c.save(c.P/'GENERATED_MANIFEST.json',{'files':files});c.clock('stratified_contrasts_checkpoint')
