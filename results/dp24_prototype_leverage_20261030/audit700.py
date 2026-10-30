import json,hashlib,collections,subprocess,datetime
from pathlib import Path
R=Path('results/dice_parity_lock_20261030'); B=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3')/R/'generated'; O=Path('results/dp24_prototype_leverage_20261030')
def sha(b):return hashlib.sha256(b).hexdigest()
def compact(x):return json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()
tracked=['notes/DICE_PARITY_LOCK_20261030.md']+[str(R/x) for x in ['PROTOCOL.json','PROTOTYPES.json','MAIN_JOBS_1024.json','MAIN_REPORT.json','MAIN_VALIDATION.json','INPUT_PINS.json','GENERATED_MANIFEST.json']]
pins={p:sha(Path(p).read_bytes()) for p in tracked}
for p in tracked: assert subprocess.check_output(['git','show','e374598c:'+p])==Path(p).read_bytes(),p
manifest=json.loads((R/'GENERATED_MANIFEST.json').read_text())['files']
bulk={}
for name in ['main.jsonl','main_rows.json','main.jobs.json']:
 m=next(x for x in manifest if x['path'].endswith('/generated/'+name)); data=(B/name).read_bytes(); assert len(data)==m['bytes'] and sha(data)==m['sha256'];bulk[name]={'bytes':len(data),'sha256':sha(data)}
files=json.loads((R/'INPUT_PINS.json').read_text()); deps={}
for item in files['files']:
 p=Path(item['path']); deps[str(p)]='missing' if not p.exists() else ('ok' if len(p.read_bytes())==item['bytes'] and sha(p.read_bytes())==item['sha256'] else 'MISMATCH')
for name,h in files['copied'].items():
 p=R/name;deps[str(p)]='ok' if sha(p.read_bytes())==h else 'MISMATCH'
assert 'MISMATCH' not in deps.values()
protos=json.loads((R/'PROTOTYPES.json').read_text())['prototypes']; prot={(x['id'],x['A'],x['replica']):x for x in protos}; fingerprints={str(k):sha(compact(v)) for k,v in prot.items()};assert len(set(fingerprints.values()))==len(fingerprints)
packets=[json.loads(x) for x in (B/'main.jsonl').open()];rows=json.loads((B/'main_rows.json').read_text()); jobs=json.loads((B/'main.jobs.json').read_text()); assert len(packets)==len(rows)==4096 and len(jobs)==3072
P={(x['trial'],x['id']):x for x in packets}; T={(x['trial'],x['id']):x for x in rows};assert len(P)==len(T)==4096 and set(P)==set(T)
J={(x['trial'],x['id']):x for x in jobs};assert len(J)==3072
alloc=collections.Counter();langs=collections.Counter(); k0keys=set(); failures=[]
for trial in sorted({x['trial'] for x in packets}):
 g={role:P[(trial,role)] for role in ['DICE24','DP24','DP24_NULL','K0']};a=g['DP24'];lang=a['language'];rep=a['replica']; book=a['book'];langs[lang]+=1;alloc[(lang,rep,book['id'])]+=1
 for role,x in g.items():
  assert x['language']==lang and x['replica']==rep and x['book']==book and x['source_hash']==a['source_hash'] and x['source_trial']==a['source_trial'] and x['block']==a['block'],(trial,role)
  row=T[(trial,role)];assert all(row[k]==x[k] for k in ('trial','id','replica','language','book'))
  if role!='DP24_NULL':
   assert all(x[k]==J[(trial,role)][k] for k in ('trial','id','replica','source_trial','block','stage'))
   assert sha(compact(x['pt']))==x['source_hash'] and x['pt']==a['pt'] and sha(compact(x['key']))==x['key_hash']
   if role in ('DP24','DICE24'):
    key=x['key']; pp=prot[(role,27 if lang=='en' else 30,rep)]; assert all(key[k]==v for k,v in pp.items())
   else:k0keys.add(x['key_hash'])
  else:
   assert x['parent_id']=='DP24'
   if x.get('FAIL'):failures.append(trial)
assert langs=={'en':512,'fi':512}
assert len({x['block'] for x in packets})==1024
out={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'commit':'e374598c','tracked_sha256':pins,'bulk':bulk,'dependency_inventory':deps,'languages':dict(langs),'allocation':[{'language':a,'replica':b,'book':c,'blocks':n} for (a,b,c),n in sorted(alloc.items())],'prototype_sha256':fingerprints,'distinct_k0_key_hashes':len(k0keys),'null_failures':failures,'packets':len(packets),'rows':len(rows),'jobs':len(jobs),'status':'PASS'}
(O/'AUTHENTICATION.json').write_text(json.dumps(out,indent=2)+'\n')
print('PASS',langs,'allocation cells',len(alloc),'null failures',len(failures),'missing dependencies',sum(v=='missing' for v in deps.values()))
