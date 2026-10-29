"""Post-seal compact descriptive receipts; frozen report/reducers remain unchanged."""
import collections,datetime,hashlib,json,pathlib
P=pathlib.Path(__file__).resolve().parent;G=P/'generated';m=G/'main';a=json.loads((m/'aggregate.json').read_text());
for name,field in [('TABLES.json','rows'),('BOOKS.json','books'),('PAIRED.json','paired'),('HISTOGRAM.json','histogram')]:
 (P/name).write_text(json.dumps(a[field],separators=(',',':'))+'\n')
stats=collections.defaultdict(collections.Counter)
for line in open(m/'physical.jsonl'):
 p=json.loads(line);s=stats[p['id']]
 for w in p['witnesses']:
  if w['fixed']:
   s['fixed']+=1;s['fixed_negative']+=not w['mask'] and not any(x['kind']=='run' for x in w['runs'])
  if w['mask']:s['mask_pairs']+=1
  for z in w['runs']:
   if z['kind']!='run':continue
   s['long_runs']+=1;s['plaintext_all']+=z['plaintext_all'];s['provisional_at_onset']+=z['provisional_at_onset'];s['retained_at_onset']+=z['retained_at_onset'];s['retained_within']+=z['retained_any'];s['guards_in_spans']+=z['guards']
source=collections.defaultdict(collections.Counter)
for line in open(m/'account.jsonl'):
 p=json.loads(line);s=source[p['cell']];s['sources']+=1
 for o in p['ops']:
  for f in ('intended','applied','protected','clipped','changed','surviving','overwritten','final_matching','realized_all_equal','realized_prefix'):s[o['kind']+'_'+f]+=o[f]
 for x in p['inherited']:
  s['inherited']+=1;s['inherited_damaged']+=x['final_matching']<x['length'];s['inherited_tokens']+=x['length'];s['inherited_matching']+=x['final_matching'];s['inherited_untouched']+=x['untouched']
summary={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'physical':stats,'source_accounting':source,'main_clean':json.loads((G/'main_clean/result.json').read_text()),'pilot_clean':json.loads((G/'pilot_clean/result.json').read_text()),'main_seal':json.loads((m/'seal.json').read_text())}
(P/'AUDIT.json').write_text(json.dumps(summary,indent=2)+'\n')
manifest=[]
for f in sorted(G.rglob('*')):
 if f.is_file():
  h=hashlib.sha256()
  with f.open('rb') as z:
   for chunk in iter(lambda:z.read(1024*1024),b''):h.update(chunk)
  manifest.append({'path':str(f.relative_to(P)),'bytes':f.stat().st_size,'sha256':h.hexdigest()})
(P/'GENERATED_MANIFEST.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':manifest},indent=2)+'\n')
print(json.dumps({'files':len(manifest),'bulk_bytes':sum(x['bytes'] for x in manifest),'physical':stats},indent=2))
