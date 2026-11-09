"""Seal ACTDEC bulk after the closeout process and its output log have closed."""
from ad1238_common import *
import ast

def main():
 clock('final_verify');disk('final_verify');entries=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()and p.name!='.gitignore'];assert len({e['path']for e in entries})==len(entries)
 for e in entries:assert pin(ROOT/e['path'])==e
 dump('BULK_MANIFEST1238',dict(utc=utc(),root='generated/ad1238',files=len(entries),bytes=sum(e['bytes']for e in entries),entries=entries,sealed_after_closed_finalize_log=True))
 parsed=[]
 for p in sorted((ROOT/'scripts').glob('ad1238*.py')):ast.parse(p.read_text());parsed.append(str(p.relative_to(ROOT)))
 # Inspect only our commits' path lists; other lanes legitimately change shared files.
 commits=subprocess.check_output(['git','log','--format=%H','--grep=^ACTDEC step1238:'],text=True).splitlines();files=set()
 for c in commits:files.update(subprocess.check_output(['git','diff-tree','--no-commit-id','--name-only','-r',c],text=True).splitlines())
 def own(p):return p.startswith(('scripts/ad1238','results/actdec_1238_20261109/','generated/ad1238/'))or p in('notes/ACTDEC_20261109.md','notes/pending/step1238_IDEAS_ROWS.md')
 assert all(own(p)for p in files),[p for p in files if not own(p)]
 checks=read(R/'FINAL_CHECKS1238.json');checks.update(python_parse=parsed,final_utc=utc(),final_awake_seconds=clock('final_complete'),bulk_files=len(entries),bulk_bytes=sum(e['bytes']for e in entries),manifest_verified=True,own_commit_path_audit=True);dump('FINAL_CHECKS1238',checks)
 subprocess.run(['git','diff','--check'],check=True);checkpoint('seal final bulk manifest and own path verification')
 print('FINAL_COMMIT',subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip());print('BULK',len(entries),sum(e['bytes']for e in entries));print('ELAPSED',checks['final_awake_seconds'])
if __name__=='__main__':main()
