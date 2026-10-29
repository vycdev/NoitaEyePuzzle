import collections,datetime,hashlib,json,pathlib
P=pathlib.Path('results/self_window_complete_screen_20261029');old=pathlib.Path('results/self_window_encoder_screen_20261029');sel=json.loads((old/'SELECTION.json').read_text()); manifest=json.loads((old/'GENERATED_MANIFEST.json').read_text()); inp=json.loads(pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane15/results/return_run_census_redteam_20261029/INPUTS.json').read_text())
def pin(p):
 p=pathlib.Path(p);h=hashlib.sha256()
 with p.open('rb') as f:
  for z in iter(lambda:f.read(1024*1024),b''):h.update(z)
 return (p.stat().st_size,h.hexdigest())
for x in sel['input_pins']:
 assert pin(x['path'])==(x['bytes'],x['sha256']); assert x in inp['files']
selected=next(x for x in manifest['files'] if x['path'].endswith('/selected.jsonl'));assert pin(selected['path'])==(selected['bytes'],selected['sha256'])
rows=[json.loads(s) for s in pathlib.Path(selected['path']).open()];assert len(rows)==len(sel['packets'])==768
cache={}
for x in sel['input_pins']:
 with open(x['path']) as f:cache[x['path']]=[json.loads(s) for s in f]
c=collections.Counter()
for cohort in ['TB3','TB6','141','O3','Q4','TS4']:
 candidates=cache[inp['cohorts'][cohort]['path']]; counts=collections.Counter(); expected=[]
 for line,p in enumerate(candidates,1):
  if (cohort!='141' and p['id']!=cohort) or p.get('control',False):continue
  lang=p['language'].lower()
  if lang in ('en','fi') and counts[lang]<64:counts[lang]+=1;expected.append(line)
 assert [r['line'] for r in rows if r['cohort']==cohort]==expected and counts=={'en':64,'fi':64}
for r,m in zip(rows,sel['packets']):
 p=r['packet']; cohort=r['cohort'];sp=inp['cohorts'][cohort]; assert p==cache[sp['path']][r['line']-1]
 assert all(m[k]==v for k,v in [('cohort',cohort),('line',r['line']),('id',p['id']),('trial',p['trial']),('stage',p['stage']),('language',p['language']),('key_hash',p['key_hash']),('source_hash',p['source_hash'])])
 assert not p.get('control',False);assert p['stage']==('screen' if cohort=='Q4' else 'confirm');assert p['id']==('TB3' if cohort=='141' else cohort)
 for field,obj in [('key_hash',p['key']),('source_hash',p['pt'])]:
  got=hashlib.sha256(json.dumps(obj,separators=(',',':'),ensure_ascii=False).encode()).hexdigest();assert got==p[field],(cohort,r['line'],field,got,p[field])
 c[(cohort,p['language'])]+=1
assert all(c[(cohort,lang)]==64 for cohort in ['TB3','TB6','141','O3','Q4','TS4'] for lang in ['en','fi'])
(P/'INPUT_AUTH.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'pass':True,'packets':len(rows),'source_key_recomputed':len(rows),'full_packet_identity':len(rows),'pinned_files':sel['input_pins'],'counts':{str(k):v for k,v in c.items()}},indent=2)+'\n');print('768 packets, phase, hashes, full original identity verified')
