"""Verify every original handoff content line survives the ledger fold."""
from pathlib import Path
import subprocess,hashlib,json,re
O=Path(__file__).resolve().parent;R=O.parents[1];ledger=(R/'notes/IDEAS.md').read_text();checks=[]
for name in sorted(p.name for p in O.glob('LEDGER_FOLD*.json')):
 for rec in json.loads((O/name).read_text())['handoffs']:
  path=rec['path']
  try:raw=subprocess.check_output(['git','show','HEAD:'+path],cwd=R,stderr=subprocess.DEVNULL)
  except subprocess.CalledProcessError:
   commit=subprocess.check_output(['git','log','-1','--format=%H','--diff-filter=D','--',path],cwd=R,text=True).strip();assert commit
   raw=subprocess.check_output(['git','show',commit+'^:'+path],cwd=R)
  assert hashlib.sha256(raw).hexdigest()==rec['sha256'],path
  content=raw.decode();content=re.sub(r'\]\((\.\./[^)]+)\)',lambda m:']('+m[1][3:]+')',content)
  lines=[s for s in content.splitlines() if s.strip() and not s.startswith('#')]
  missing=[s for s in lines if s not in ledger];assert not missing,(path,missing)
  checks.append({'step':rec['step'],'source_sha256_matches':True,'all_original_nonheading_lines_preserved':True,'lines':len(lines)})
assert len(checks)==sum(len(json.loads(p.read_text())['handoffs']) for p in O.glob('LEDGER_FOLD*.json')) and len({x['step'] for x in checks})==len(checks)
(O/'FOLD_INTEGRITY.json').write_text(json.dumps({'handoffs':len(checks),'original_nonheading_lines':sum(x['lines'] for x in checks),'all_pass':True,'checks':checks},indent=2)+'\n')
print(json.dumps({'handoffs':len(checks),'original_nonheading_lines':sum(x['lines'] for x in checks),'all_pass':True}))
