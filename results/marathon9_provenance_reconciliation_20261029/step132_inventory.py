import json,subprocess,hashlib,datetime
from pathlib import Path
base=Path('/Users/vycdev/code'); out=Path('results/marathon9_provenance_reconciliation_20261029'); target='results/marathon9_20261029/PROVENANCE.json'; commit='5032d9f608b5af2ea10553a730ce8e25bfb32a46'; inventory=[]
def git(root,*args):
 p=subprocess.run(['git','-C',str(root),*args],capture_output=True,text=True,timeout=30);return {'status':p.returncode,'stdout':p.stdout.strip(),'stderr':p.stderr.strip()}
for i in range(1,16):
 root=base/('NoitaEyePuzzle' if i==1 else f'NoitaEyePuzzle-lane{i}');path=root/target
 row={'clone':str(root),'clone_exists':root.is_dir(),'receipt_exists':path.is_file()}
 if path.is_file():
  b=path.read_bytes();row.update(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
 if (root/'.git').exists():
  row['exact_path_log_all_refs']=git(root,'log','--all','--format=%H %aI %s','--',target);row['head_tree']=git(root,'ls-tree','HEAD','--',target);row['original_commit_tree']=git(root,'ls-tree',commit,'--',target)
 inventory.append(row)
# Authenticate committed sources to the original delivery object, not today's working tree alone.
root=base/'NoitaEyePuzzle-lane11'; receiptpaths=['results/marathon9_20261029/PROTOCOL.json','results/marathon9_20261029/PROTOCOL.sha256','results/marathon9_20261029/GENERATED_MANIFEST.json','results/marathon9_20261029/DELIVERY_CODE_MANIFEST.json','results/marathon9_20261029/OPERATIONS_ADDENDUM.json','results/marathon9_20261029/REPRODUCE.md']
objects=[]
for path in receiptpaths:
 p=subprocess.run(['git','-C',str(root),'show',f'{commit}:{path}'],capture_output=True,timeout=30); current=(base/'NoitaEyePuzzle-lane3'/path)
 objects.append({'path':path,'show_status':p.returncode,'commit_bytes':len(p.stdout),'commit_sha256':hashlib.sha256(p.stdout).hexdigest() if p.returncode==0 else None,'current_matches_commit':p.returncode==0 and current.is_file() and p.stdout==current.read_bytes()})
(out/'INVENTORY.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'original_commit':commit,'locations':inventory,'original_commit_objects':objects},indent=2)+'\n')
