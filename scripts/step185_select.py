import json,pathlib,hashlib,collections,datetime
base=pathlib.Path('results/self_window_encoder_screen_20261029'); g=base/'generated'; inp=json.loads(pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane15/results/return_run_census_redteam_20261029/INPUTS.json').read_text()); names=['TB3','TB6','141','O3','Q4','TS4']; selected=[]; pins=[]
for path in sorted({inp['cohorts'][k]['path'] for k in names}):
 p=pathlib.Path(path); h=hashlib.sha256(p.read_bytes()).hexdigest(); expected=next(x for x in inp['files'] if x['path']==path); assert (p.stat().st_size,h)==(expected['bytes'],expected['sha256']);pins.append(expected)
for name in names:
 spec=inp['cohorts'][name]; counts=collections.Counter(); rows=[]
 with open(spec['path']) as f:
  for line_no,line in enumerate(f,1):
   x=json.loads(line)
   if name=='141': ok=True
   else: ok=x['id']==name
   if not ok or x.get('control',False): continue
   lang=x['language'].lower()
   if lang in ('en','fi') and counts[lang]<64:
    counts[lang]+=1; rows.append({'cohort':name,'line':line_no,'packet':x})
 assert counts=={'en':64,'fi':64},(name,counts)
 selected+=rows
(g/'selected.jsonl').write_text(''.join(json.dumps(x,separators=(',',':'))+'\n' for x in selected))
meta=[{'cohort':r['cohort'],'line':r['line'],'id':r['packet']['id'],'trial':r['packet']['trial'],'language':r['packet']['language'],'stage':r['packet']['stage'],'key_hash':r['packet']['key_hash'],'source_hash':r['packet']['source_hash']} for r in selected]
(base/'SELECTION.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'rule':'first 64 original non-control packets of each language, in manifest file order, per named cohort; 141 selects all IDs in its dedicated file; Q4 screen only','input_pins':pins,'packets':meta},indent=2)+'\n')
print(collections.Counter((r['cohort'],r['packet']['language']) for r in selected))
