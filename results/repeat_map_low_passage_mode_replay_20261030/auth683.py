import json,hashlib,pathlib,subprocess,datetime
D=pathlib.Path(__file__).resolve().parent; ROOT=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle'); S=ROOT/'results/repeat_map_delay_tension_20261030'
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
manifest=json.loads((S/'GENERATED_MANIFEST.json').read_text()); names=['generated/main/jobs.json','generated/main/packets.jsonl','generated/main/rows.jsonl','generated/main/packets.jsonl.IO.json']; checks=[]
for name in names:
 p=S/name; spec=next(x for x in manifest['files'] if x['path'].endswith('/'+name)); got=sha(p); assert got==spec['sha256'] and p.stat().st_size==spec['bytes']; checks.append({'path':str(p),'bytes':p.stat().st_size,'sha256':got,'authority':'661 generated manifest'})
# All observed factory/public dependencies: compare to 661's committed pre-fresh seal, prior 644 authentication, or bulk manifest.
seal=json.loads((S/'PRE_FRESH_SEAL.json').read_text())['files']; auth=json.loads((S/'AUTHENTICATION.json').read_text())['files']; io=json.loads((S/'generated/main/packets.jsonl.IO.json').read_text()); missing=[]
for raw in io:
 p=pathlib.Path(raw)
 if p==S/'generated/main/jobs.json':continue
 if not p.is_file():missing.append(raw);continue
 candidates=[x for x in seal+manifest['files'] if str(p).endswith(x['path'])]
 # 661 copy of inherited closure maps to 644 authenticated path.
 if '/reused611/' in raw:
  tail=raw.split('/reused611/',1)[1]; candidates += [x for x in auth if x['path'].endswith('/reused611/'+tail)]
 got=sha(p); matched=any(x['sha256']==got and x['bytes']==p.stat().st_size for x in candidates)
 if not matched: missing.append(raw)
 checks.append({'path':raw,'bytes':p.stat().st_size,'sha256':got,'authenticated':matched})
assert not missing,missing
for x in seal:
 p=ROOT/x['path']; assert p.exists() and sha(p)==x['sha256'] and p.stat().st_size==x['bytes']
commit_checks=[]
for commit,path in [('99caea60','results/repeat_map_delay_tension_20261030/GENERATED_MANIFEST.json'),('99caea60','results/repeat_map_delay_tension_20261030/PRE_FRESH_SEAL.json'),('99caea60','results/repeat_map_delay_tension_20261030/AUTHENTICATION.json'),('99caea60','results/repeat_map_delay_tension_20261030/worker661.cjs'),('5e91fa8c','notes/R63_HELD_OUT_CARD_20261030.md'),('99caea60','notes/REPEAT_MAP_DELAY_TENSION_20261030.md')]:
 raw=(ROOT/path).read_bytes();assert raw==subprocess.check_output(['git','show',commit+':'+path]);commit_checks.append({'commit':commit,'path':path,'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw)})
(D/'INPUTS.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'main_and_factory_files':checks,'commit_pin_byte_comparisons':commit_checks,'pre_fresh_seal_files_verified':len(seal),'field_inventory':'arm=id, trial, language, book{id,language,start}, source_hash=sha256(JSON pt), key_hash=sha256(JSON complete key including id/delay); key deck/read/S separately fingerprinted in own census. Job stage/null/control validated.', 'source':'661 committed generated manifest, 661 pre-fresh seal, 644 authentication; no active study inputs'},indent=2,sort_keys=True)+'\n')
print('PASS',len(checks),len(seal))
