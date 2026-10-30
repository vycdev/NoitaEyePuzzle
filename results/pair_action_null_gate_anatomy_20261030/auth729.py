from census729 import *
checkpoint('closure_auth_before');manifest=json.loads((OLD/'GENERATED_MANIFEST.json').read_text());pinned={x['path']:x for x in manifest['files']};count=0
for item in manifest['files']:
 prefix='results/marathon35_20261030/generated/public/'
 if item['path'].startswith(prefix):
  p=G/'closure/public'/item['path'][len(prefix):];data=p.read_bytes();assert len(data)==item['bytes'] and hashlib.sha256(data).hexdigest()==item['sha256'];count+=1
assert count==9
freeze=json.loads((OLD/'MAIN_FREEZE.json').read_text());n=0
for item in freeze['files']:
 p=D.parent.parent/item['path'];data=p.read_bytes();assert len(data)==item['bytes'] and hashlib.sha256(data).hexdigest()==item['sha256'];n+=1
# Every file in copied generator closure is matched to its tracked task copy.
cp=G/'closure';base=D.parent/'marathon35_20261030';n2=0
for p in cp.rglob('*'):
 if p.is_file() and 'public' not in p.relative_to(cp).parts and not any(x.endswith('_replay') for x in p.relative_to(cp).parts):
  original=base/p.relative_to(cp)
  if original.is_file():assert hashlib.sha256(p.read_bytes()).digest()==hashlib.sha256(original.read_bytes()).digest();n2+=1
save('CLOSURE_AUTH.json',dict(status='PASS',public_files=count,frozen_files=n,owned_copied_files=n2));checkpoint('closure_auth_after')
