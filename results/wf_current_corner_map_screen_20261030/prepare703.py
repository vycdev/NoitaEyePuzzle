#!/Users/vycdev/eyeloop/venv/bin/python
"""Authenticate committed 661 and 465 inputs, mirror books, freeze allocation."""
import hashlib,json,pathlib,shutil,datetime
D=pathlib.Path(__file__).resolve().parent; ROOT=D.parents[1]; G=D/'generated'; G.mkdir(exist_ok=True)
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for x in iter(lambda:f.read(1048576),b''):h.update(x)
 return h.hexdigest()
def save(p,v):p.write_text(json.dumps(v,indent=2,sort_keys=True)+'\n')
ref=ROOT/'results/repeat_map_delay_tension_20261030'; auth=json.loads((ref/'AUTHENTICATION.json').read_text()); pins=[]
for x in auth['files']:
 p=ROOT/x['path']
 if not p.exists():raise RuntimeError('missing committed closure '+str(p))
 if p.stat().st_size!=x['bytes'] or digest(p)!=x['sha256']:raise RuntimeError('661 authentication mismatch '+str(p))
 pins.append(x)
wf=ROOT/'results/wf_corner_confirmation_v3_20261030'; old=json.loads((wf/'AUTHENTICATION.json').read_text()); pinswf=[]
for name in ('keys437.cjs','keys450.cjs','keys426.cjs','keys419.cjs','keys406.cjs','canonical419.cjs','PROTOCOL.json','INPUT_CLOSURE.json'):
 p=wf/name; q=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane10/results/wf_corner_confirmation_v3_20261030')/name
 if not p.is_file() or not q.is_file() or digest(p)!=digest(q):raise RuntimeError('WF dependency mismatch '+name)
 pinswf.append({'path':str(p.relative_to(ROOT)),'bytes':p.stat().st_size,'sha256':digest(p)})
books=json.loads((ref/'reused611/vendor/results/fingerprint_catalogue_20261029/PROTOCOL.json').read_text())['source']['books']; mirror=[]
for b in books:
 src=ROOT/b['path']; dest=G/'public'/b['path']
 if digest(src)!=b['sha256']:raise RuntimeError('book pin '+b['path'])
 dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dest)
 if digest(dest)!=b['sha256']:raise RuntimeError('book mirror '+b['path'])
 mirror.append({'path':b['path'],'bytes':dest.stat().st_size,'sha256':digest(dest),'language':b['language']})
def allocate(base,n):
 # Fixed quotas differ at most one within language and per book.
 quotas=[n//2//3+(i<n//2%3) for i in range(3)]+[n//2//6+(i<n//2%6) for i in range(6)]
 chosen=[]; t=base
 while sum(quotas):
  i=t%9
  if quotas[i]:chosen.append(t);quotas[i]-=1
  t+=1
 return chosen
main=allocate(703200000,1024);pilot=allocate(703100000,16)
# Select quotas from already allocated source blocks, solely on trial/book identity.
quotas=[43,43,42,22,22,21,21,21,21]; subset=[]
for t in main:
 i=t%9
 if quotas[i]:subset.append(t);quotas[i]-=1
assert not any(quotas) and len(subset)==256
save(D/'AUTHENTICATION.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'661_committed_files':pins,'wf_local_matches_lane10':pinswf,'books':mirror,'scope':'Byte authentication only; no measurement reducers imported.'})
save(D/'ALLOCATION.json',{'pilot':pilot,'main':main,'null_subset':subset,'ordering':'ascending trial, WF11 then K0, own null immediately after original','source_namespace':703000000,'pilot_base':703100000,'main_base':703200000,'originals':2048,'null_attempts':512})
print('authenticated',len(pins),'committed 661 files,',len(pinswf),'WF files, nine books; allocation frozen')
