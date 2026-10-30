import collections, hashlib, json, pathlib, subprocess, time
ROOT=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle')
D=ROOT/'results/repeat_map_delay_tension_20261030'
OUT=pathlib.Path('results/repeat_map_gate_relaxations_20261030')
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def check_entries(entries):
 out=[]
 for e in entries:
  p=ROOT/e['path']; exists=p.is_file(); actual=digest(p) if exists else None
  out.append(dict(path=str(p),expected=e['sha256'],actual=actual,bytes=p.stat().st_size if exists else None,ok=exists and actual==e['sha256'] and p.stat().st_size==e['bytes']))
 return out
start=time.time(); manifest=json.loads((D/'GENERATED_MANIFEST.json').read_text()); auth=json.loads((D/'AUTHENTICATION.json').read_text())
# Authenticate manifest and dependency list as committed, not by mutable local assertion.
def git_equal(commit,path):
 b=subprocess.check_output(['git','show',f'{commit}:{path}']); p=ROOT/path
 return dict(path=str(p),commit=commit,committed_sha256=hashlib.sha256(b).hexdigest(),working_sha256=digest(p),ok=b==p.read_bytes())
pins=[git_equal('99caea60','results/repeat_map_delay_tension_20261030/'+p) for p in ('GENERATED_MANIFEST.json','AUTHENTICATION.json','PROTOCOL_661.json')]
pins += [git_equal('5e91fa8c','results/r63_held_out_card_20261030/AUTHENTICATION.json')]
files=check_entries(manifest['files']); deps=check_entries(auth['files']+auth['saved644'])
result=dict(start_utc='2026-10-30T11:59:58Z',pins=pins,manifest_files=files,dependency_files=deps,manifest_ok=all(x['ok'] for x in files),dependency_ok=all(x['ok'] for x in deps))
(OUT/'INPUTS.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'pins':all(x['ok'] for x in pins),'manifest_bad':[x['path'] for x in files if not x['ok']],'dependency_bad':[x['path'] for x in deps if not x['ok']],'seconds':time.time()-start}))
a644=json.loads((ROOT/'results/r63_held_out_card_20261030/AUTHENTICATION.json').read_text())
closure=check_entries(a644['code']+a644['generated']); result['closure_632']=closure; result['closure_632_ok']=all(x['ok'] for x in closure)
jobs=json.loads((D/'generated/main/jobs.json').read_text()); roles=collections.Counter(); groups={}; errors=[]; books=collections.Counter(); count=0
with (D/'generated/main/packets.jsonl').open() as ps, (D/'generated/main/rows.jsonl').open() as rs:
 for q,pl,rl in zip(jobs,ps,rs,strict=True):
  p=json.loads(pl); r=json.loads(rl); count+=1
  for k in ('id','stage','trial'):
   if q[k]!=p[k] or q[k]!=r[k]: errors.append((count,'identity',k))
  if q['null'] or p['control'] or r['control']: errors.append((count,'unexpected_control'))
  ident=(p['trial'],p['id']); roles[p['id']]+=1
  pt=json.dumps(p['pt'],separators=(',',':'),ensure_ascii=False).encode(); h=hashlib.sha256(pt).hexdigest()
  if h!=p['source_hash']: errors.append((count,'source_hash'))
  if p['book']!=r['book'] or p['language']!=r['language'] or p['book']['language']!=p['language']:errors.append((count,'book'))
  g=groups.setdefault(p['trial'],{'pt':pt,'hash':h,'book':p['book'],'language':p['language'],'roles':set()})
  if g['pt']!=pt or g['hash']!=h or g['book']!=p['book'] or g['language']!=p['language']:errors.append((count,'shared_source'))
  if p['id'] in g['roles']:errors.append((count,'duplicate_role'))
  g['roles'].add(p['id']); books[(p['language'],str(p['book']['id']))]+=1
expected={'K0':16384,'R_6_3':16384,'R_8_0':4096,'R_6_2':4096,'R_4_3':4096}
coverage=collections.Counter(tuple(sorted(g['roles'])) for g in groups.values()); expcov={tuple(sorted(expected)):4096,tuple(sorted(['K0','R_6_3'])):12288}
result['allocation']={'count':count,'counts':dict(roles),'coverage':{','.join(k):v for k,v in coverage.items()},'book_packet_counts':{','.join(k):v for k,v in books.items()},'errors':errors,'ok':count==45056 and dict(roles)==expected and dict(coverage)==expcov and not errors,'source_hash_method':'SHA-256 compact JSON of full pt arrays; shared actual pt, hash and metadata checked within every trial','seconds_including_hashes':time.time()-start}
(OUT/'INPUTS.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'closure_bad':[x['path'] for x in closure if not x['ok']],'allocation':result['allocation']}))
