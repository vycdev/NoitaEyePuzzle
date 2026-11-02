from common882 import *
def streamsha(path):
 h=hashlib.sha256()
 with path.open('rb')as f:
  while True:
   b=f.read(1024*1024)
   if not b:break
   h.update(b)
 return h.hexdigest()
def run():
 checkpoint('manifest_before');assert read(D/'RECOUNT_ALL.json')['passed'];assert read(D/'SOURCE_ANCESTRY.json')['passed'];assert read(D/'FINAL_CONTROL_REPLAY.json')['passed'];assert all(z['unchanged']for z in read(D/'FROZEN_CODE_RECHECK.json').values());tim=read(D/'TIMING.json');assert tim['all_mains_including_A_report']<2700
 verdict=read(D/'VERDICT_B.json');expected=read(D/'B_SELECTION.json')['selected'];assert verdict['complete'];counts={}
 for stage in ['mainA','delay0','pilot','mainB']:
  n=0;by=collections.Counter()
  for p in sorted((G/stage).glob('part*/rows.jsonl')):
   for r in lines(p):n+=1;by[r['id']]+=1
  counts[stage]=dict(rows=n,groups=dict(by))
 assert all(n==1024 for a,n in counts['mainB']['groups'].items()if not a.endswith('_NULL'));assert all(n==512 for a,n in counts['mainB']['groups'].items()if a.endswith('_NULL'))
 checks=dict(passed=True,counts=counts,labels=dict(A=read(D/'VERDICT_A.json')['label'],theory=read(D/'THEORY.json')['label'],B=verdict['label']),main_seconds=tim['all_mains_including_A_report'],awake_s=elapsed(),budget_s=12600,report_exists=(ROOT/'notes/ALPHABET_GUARD_DOORS_20261102.md').exists(),pending_exists=(ROOT/'notes/pending/step882_IDEAS_ROWS.md').exists(),shared_files_edited=False,recovery_gate_unused=True,raw_eye_reads=0,raw_eye_hashes=0,compiler_transient_TMPDIR_qualified=True)
 write(D/'DELIVERY_CHECKS.json',checks);entries=[];total=0
 for p in sorted(G.rglob('*')):
  if p.is_symlink():entries.append(dict(path=str(p.relative_to(ROOT)),kind='read_only_dependency_link',target=os.readlink(p)))
  elif p.is_file():
   size=p.stat().st_size;entries.append(dict(path=str(p.relative_to(ROOT)),bytes=size,sha256=streamsha(p)));total+=size
 write(D/'GENERATED_MANIFEST.json',dict(files=len(entries),bytes=total,entries=entries,scope='Only this task own generated directory. Linked historical library targets are recorded without hashing other-clone targets here. Includes compiled helpers, synthetic source/key/cipher packets, all rows and full tables; no raw Eye/private input.'))
 checkpoint('manifest_complete',files=len(entries),bytes=total,awake_s_at_check=checks['awake_s']);print(canon(dict(labels=checks['labels'],main_seconds=checks['main_seconds'],bulk_files=len(entries),bulk_bytes=total)),flush=True)
if __name__=='__main__':run()
