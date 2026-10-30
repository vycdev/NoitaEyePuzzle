#!/Users/vycdev/eyeloop/venv/bin/python
import json,hashlib,pathlib,datetime
roots=[pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle'),pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane3')]
configs=[('r63_held_out_card_20261030',['generated/main/jobs.json','generated/main/packets.jsonl','generated/main/rows.jsonl']),('dice_parity_lock_20261030',['generated/main.jobs.json','generated/main.jsonl','generated/main_rows.json'])]
out=[]
for root,(d,paths) in zip(roots,configs):
 base=root/'results'/d; manifest=json.loads((base/'GENERATED_MANIFEST.json').read_text()); by={e['path']:e for e in manifest['files']}
 for rel in paths:
  f=base/rel; k='results/'+d+'/'+rel; expected=by[k]; h=hashlib.sha256()
  with f.open('rb') as stream:
   for chunk in iter(lambda:stream.read(1024*1024),b''): h.update(chunk)
  item={'path':str(f),'size':f.stat().st_size,'sha256':h.hexdigest(),'expected_sha256':expected['sha256'],'expected_size':expected['bytes']};item['match']=item['sha256']==item['expected_sha256'] and item['size']==item['expected_size'];out.append(item)
print(json.dumps({'stage':'main input manifest checks','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':out,'all_match':all(x['match'] for x in out)},indent=2))
