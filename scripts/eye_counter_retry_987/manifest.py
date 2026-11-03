"""Pin this run's ignored bulk outputs and final source without reading other runs."""
import hashlib,json,os,shutil
from common import *
def sha(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  while block:=f.read(4*1024*1024):h.update(block)
 return h.hexdigest()
def main():
 clock('manifest_start');cache=ROOT/'scripts/eye_counter_retry_987/__pycache__';relocated=False
 if cache.exists():
  dest=GEN/'bootstrap_pycache'
  if not dest.exists():shutil.move(str(cache),str(dest));relocated=True
 groups={n:dict(files=0,bytes=0,hash=hashlib.sha256()) for n in ['home','cache','tmp','bootstrap_pycache']};files=[]
 for p in sorted(GEN.rglob('*')):
  if p.is_symlink():continue
  if not p.is_file():continue
  rel=p.relative_to(GEN);n=rel.parts[0];size=p.stat().st_size;digest=sha(p)
  if n in groups:
   g=groups[n];g['files']+=1;g['bytes']+=size;g['hash'].update((str(rel)+'\0'+str(size)+'\0'+digest+'\n').encode())
  else:files.append([str(rel),size,digest])
 caches={n:dict(files=g['files'],bytes=g['bytes'],tree_sha256=g['hash'].hexdigest()) for n,g in groups.items()}
 sources=[]
 for p in sorted((ROOT/'scripts/eye_counter_retry_987').iterdir()):
  if p.is_file():sources.append([str(p.relative_to(ROOT)),p.stat().st_size,sha(p)])
 checks=[];tc=json.loads((OUT/'TOOLCHAIN.json').read_text())
 for r in tc['checks']:
  p=Path(r['path']);actual=sha(p);checks.append(dict(path=r['path'],sha256=actual,matched_initial=actual==r['sha256']))
 assert all(r['matched_initial'] for r in checks)
 dump(OUT/'TOOLS_PRESERVED.json',dict(checks=checks,all_matched=True,old_receipts_modified=False))
 result=dict(root=str(GEN.relative_to(ROOT)),columns=['path relative to generated','bytes','sha256'],bulk_files=files,ephemeral_cache_tree_summaries=caches,source_columns=['repository path','bytes','sha256'],sources=sources,bootstrap_cache_relocated=relocated or (GEN/'bootstrap_pycache').exists(),regeneration='README.md in scripts/eye_counter_retry_987 gives the serial command order; use the pinned venv and tools. A future replay requires a fresh owner-authorized window/output root because common.py enforces this run\'s fixed start and 12,600-second cap.',cache_qualification='Cache tree hash concatenates sorted relative path, NUL, size, NUL, file sha256, newline. Runtime cache bytes need not replay identically; scientific bulk and source files are individually pinned.',no_game_binaries_or_archives_committed=True)
 (OUT/'MANIFEST.json').write_text(json.dumps(result,separators=(',',':'))+'\n');clock('manifest_complete',bulk_files=len(files),bootstrap_cache_relocated=relocated)
if __name__=='__main__':main()
