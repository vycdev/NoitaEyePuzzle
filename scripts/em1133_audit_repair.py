"""Exact-path replay of frozen reservation metadata; no broad discovery."""
from em1133_stage0 import allowed,STEPS
from em1133_common import *
def administrative_paths(root):
 tags=['RESERV','SOURCE','BOOK','CORPUS','USAGE','SELECTION','FRESHNESS','PINS','SELECTOR','SCORER'];patterns=[f'results/*/*{tag}*.json' for tag in tags for tag in [tag,tag.lower()]]
 paths=subprocess.check_output(['git','ls-files','--',*patterns],cwd=root,text=True).splitlines()
 return sorted({p for p in paths if allowed(p)})
def main():
 clock('reservation_exact_path_reaudit_before');old=read(G/'freshness_inventory.json');heads={r['lane']:r['head'] for r in old['heads']};unique={}
 for row in old['rows']:
  assert allowed(row['path']),'FAIL_CLOSED_BEFORE_CONTENT';unique.setdefault(row['sha256'],row)
 grouped=collections.defaultdict(list)
 for row in unique.values():grouped[row['lane']].append(row)
 verified=[]
 for lane,rows in grouped.items():
  root=ROOT.with_name('NoitaEyePuzzle' if lane==1 else f'NoitaEyePuzzle-lane{lane}');head=heads[lane];raw=subprocess.check_output(['git','cat-file','--batch'],cwd=root,input=''.join(head+':'+r['path']+'\n' for r in rows).encode());pos=0
  for row in rows:
   end=raw.index(b'\n',pos);header=raw[pos:end];pos=end+1;assert not header.endswith(b' missing');size=int(header.split()[-1]);data=raw[pos:pos+size];pos+=size+1;assert size==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256'];verified.append(row)
 write(R/'RESERVATION_EXACT_PATH_REAUDIT1133.json',dict(status='PASS',original_records=len(old['rows']),unique_metadata_blobs=len(verified),exact_allowlist_before_every_content_read=True,inventory=pin(G/'freshness_inventory.json'),qualification='Original initial discovery listed committed result filenames before filtering; broader than the exact-path rule. No excluded namespace content was read/hashed. This replay opens only exact already-allowlisted metadata at the original frozen commits, deduplicated by its recorded SHA256. The supplied future discovery adapter uses only explicit administrative filename patterns. It does not grant freshness assurance to unavailable/protected steps.',future_discovery_test_paths=len(administrative_paths(ROOT)),running_namespaces='1130/rj1130 and1132/cf1132 committed reservation metadata only.'))
 clock('reservation_exact_path_reaudit_complete',unique_blobs=len(verified));checkpoint('stage5 exact-path freshness re-audit and discovery correction')
if __name__=='__main__':main()
