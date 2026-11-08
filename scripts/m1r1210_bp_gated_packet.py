"""Exact cached public puzzle packet loader, callable only after published PASS.

Definition/import never opens Eye bytes. Donor clones are read-only; a missing
local ignored cache can be restored from the exact historical framed packet.
"""
from m1r1210_bp_common import *
def load_after_pass(gate_path,freeze_path,relative_cache,expected_sha):
 gate_path=Path(gate_path);freeze_path=Path(freeze_path);g=read(gate_path);f=read(freeze_path)
 assert g['status']=='PASS'and g['owner_gate_credit']and g['plant_successes']>=3
 assert f['gate']==pin(gate_path)
 published=subprocess.check_output(['git','show','origin/main:'+str(freeze_path.relative_to(ROOT))]);assert hashlib.sha256(published).hexdigest()==pin(freeze_path)['sha256']
 assert expected_sha==SHA
 roots=[ROOT,Path('/Users/vycdev/code/NoitaEyePuzzle-lane3'),Path('/Users/vycdev/code/NoitaEyePuzzle-longjob-m1family_1200')]
 seen=set()
 for root in roots:
  p=root/relative_cache
  if p in seen:continue
  seen.add(p)
  if not p.is_file():continue
  raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()==expected_sha;z=json.loads(raw);ct=z['ciphertext'];assert list(map(len,ct))==L
  return ct,dict(source=str(p),sha256=expected_sha,bytes=len(raw),restored_from_read_only_donor=root!=ROOT)
 raise FileNotFoundError('Exact pinned public framed packet unavailable at the three frozen cache locations; no Eye R call launched')
