#!/Users/vycdev/eyeloop/venv/bin/python
import hashlib,json,pathlib,datetime
root=pathlib.Path(__file__).resolve().parents[2]
lane=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle')
old=root/'results/r63_held_out_card_20261030'
out=root/'results/r80_held_out_card_20261030'
def check(entries,base):
 ok=[];bad=[]
 for e in entries:
  p=base/e['path']
  if not p.is_file():bad.append({'path':e['path'],'error':'missing'});continue
  b=p.read_bytes();h=hashlib.sha256(b).hexdigest()
  if h!=e['sha256'] or ('bytes' in e and len(b)!=e['bytes']):bad.append({'path':e['path'],'error':'mismatch','actual_sha256':h,'bytes':len(b)})
  else:ok.append(e['path'])
 return {'checked':len(entries),'passed':len(ok),'failures':bad}
a=json.loads((old/'AUTHENTICATION.json').read_text());f=json.loads((old/'FREEZE_644.json').read_text());s=json.loads((old/'RESEARCH_SEAL.json').read_text())
manifest=json.loads((root/'results/action_strength_dose_v2_20261030/GENERATED_MANIFEST.json').read_text())
confirmation=[e for e in manifest['files'] if e['path'].endswith(('confirmation/packets.jsonl','confirmation/scores.jsonl'))]
result={'632_confirmation':check(confirmation,lane),'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'644_frozen':check(f['files'],root),'644_research_code':check(s['code'],root),'632_code':check(a['code'],root),'632_generated':check(a['generated'],lane)}
(out/'AUTHENTICATION.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
print(json.dumps(result,indent=2))
