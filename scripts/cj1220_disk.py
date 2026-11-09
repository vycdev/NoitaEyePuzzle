"""Audited, manifest-first cleanup of one whole unpinned old output subtree."""
from cj1220_common import *

MANIFEST=R/'DISK1220_MANIFEST.json'
CANDIDATE='generated/fg1179/outputs'

def prepare():
 clock('stage0_dependency_audit')
 files=subprocess.check_output(['git','ls-files'],text=True).splitlines()
 allow=[]
 for s in files:
  if not s.startswith(('scripts/','results/','notes/')):continue
  ids=[int(x)for x in re.findall(r'(?<![0-9])(1[0-9]{3})(?![0-9])',s)]
  recent=any(1186<=i<=1220 for i in ids)
  report=s.startswith('notes/') and re.search(r'_2026110[89]\.md$',s) and '/pending/'not in s
  if (recent or report) and Path(s).suffix in ('.py','.cpp','.json','.jsonl','.md','.txt','.sh'):allow.append(s)
 hits=[]
 for s in allow:
  for no,line in enumerate((ROOT/s).read_text(errors='replace').splitlines(),1):
   if 'generated/fg1179/'in line or 'fg1179_'in line:
    hits.append(dict(path=s,line=no,text=line))
 # No recent reader, receipt pin or glob points inside this candidate. The
 # input and menu siblings have exact recent readers and are preserved whole.
 forbidden=[x for x in hits if CANDIDATE in x['text']]
 assert not forbidden,forbidden
 assert not subprocess.check_output(['git','ls-files',CANDIDATE],text=True).strip()
 subprocess.run(['git','check-ignore',CANDIDATE],check=True)
 p=ROOT/CANDIDATE
 assert p.is_dir() and not p.is_symlink()
 stats=[q.lstat()for q in p.rglob('*')if q.is_file()]
 write(G/'disk_dependency_allowlist.json',allow)
 write(G/'disk_fg1179_reference_hits.json',hits)
 write(MANIFEST,dict(status='PROPOSED_BEFORE_DELETION',start_utc=START.isoformat(),audit_utc=dt.datetime.now(dt.timezone.utc).isoformat(),free_before_bytes=shutil.disk_usage(ROOT).free,candidates=[dict(path=CANDIDATE,logical_bytes=sum(x.st_size for x in stats),allocated_bytes=sum(x.st_blocks*512 for x in stats),files=len(stats),step=1179,reason='Whole ignored outputs subtree from step1179. No exact reader, receipt, freeze, task reference or glob inside it in the post1186 allowlist; no imported recent helper reads it. Older output archives are dispensable under this directed cleanup. No candidate file contents were read or hashed.')],preserved_whole=['generated/fg1179/inputs','generated/fg1179/menu','generated/fg1179/answers','generated/cd1186','generated/m104_1193','generated/cr1197','generated/bm1203','generated/bp1206','generated/m1r1210','generated/jc1215','generated/cj1218'],audit_files=len(allow),allowlist=pin(G/'disk_dependency_allowlist.json'),reference_hits=pin(G/'disk_fg1179_reference_hits.json'),protected_exact_refs=[x for x in hits if 'generated/fg1179/'in x['text']],required_dependency_families=['cd1186','m104_1193','cr1197','bm1203','bp1206','m1r1210','jc1215','cj1218','PINS1218'],rule='A reference must read/glob an exact path inside the candidate; bare names and prompts are not references. Input/answer subtrees remain whole. Nothing outside this clone is mutated.'))
 checkpoint('stage0 DISK1220_MANIFEST before deletion')

def delete():
 clock('stage0_before_deletion')
 f=read(MANIFEST)
 assert f['status']=='PROPOSED_BEFORE_DELETION'
 # Require the exact manifest in origin/main before a single deletion.
 committed=subprocess.check_output(['git','show','origin/main:'+str(MANIFEST.relative_to(ROOT))])
 assert hashlib.sha256(committed).hexdigest()==pin(MANIFEST)['sha256']
 before=shutil.disk_usage(ROOT).free
 for e in f['candidates']:
  assert e['path']==CANDIDATE
  p=ROOT/e['path'];assert p.is_dir() and not p.is_symlink()
  shutil.rmtree(p)
 after=shutil.disk_usage(ROOT).free
 write(R/'DISK1220.json',dict(status='DELETED_MANIFEST_PUSHED_FIRST',manifest=pin(MANIFEST),manifest_commit=subprocess.check_output(['git','log','-1','--format=%H','--',str(MANIFEST.relative_to(ROOT))],text=True).strip(),before_bytes=before,after_bytes=after,observed_free_gain_bytes=after-before,deleted_allocated_bytes=sum(x['allocated_bytes']for x in f['candidates']),deleted_logical_bytes=sum(x['logical_bytes']for x in f['candidates']),target_15GiB_met=after>=15*1024**3,utc=dt.datetime.now(dt.timezone.utc).isoformat(),candidate_contents_read_or_hashed=False))
 # Reverify all 1218 pins except the explicitly unopened Eye bytes. The path
 # and expected digest are checked against the pushed historical commitment.
 old=read(ROOT/'results/cribjob_1218_20261109/PINS1218.json');checks=[]
 for e in old['pins']+[old['freeze1193'],old['readability']]:
  a=pin(e['path']);assert a['sha256']==e['sha256'];checks.append(a)
 for e in read(ROOT/'results/cribjob_1218_20261109/PILOT_FREEZE1218.json')['code']:
  assert pin(e['path'])['sha256']==e['sha256']
 eye=old['Eye_packet_digest_only'];p=ROOT/eye['path']
 assert p.stat().st_size==eye['bytes'] and eye['sha256']==SHA
 write(R/'PINS1220.json',dict(status='PASS_UNOPENED_EYE_COMMITMENT',verified=checks,legacy_pilot_code_verified=True,Eye_packet_expected=eye,Eye_packet_exists_and_size_matches=True,Eye_packet_opened_or_hashed=False,Eye_digest_reverification='Deferred until the frozen authorized job; this synthetic-only executor verifies the pushed PINS1218 digest commitment and file stat without opening an Eye byte.',a27_rule_sha256=RULE))
 clock('stage0_complete')
 checkpoint('stage0 whole old output subtree removed and pins reverified')

if __name__=='__main__':
 prepare() if '--manifest' in sys.argv else delete()
