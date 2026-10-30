"""Replay the corrected screen in a new isolated tree; never overwrite receipts."""
from common747 import *
import shutil,subprocess
def main():
 dest=G/'standalone_reproduction';dest.mkdir(exist_ok=False)
 task=dest/'results/eye_map_source_20261030';task.mkdir(parents=True)
 for src in P.iterdir():
  if src.is_file() and src.suffix in ('.py','.cjs','.cpp','.json'):shutil.copyfile(src,task/src.name)
 for r in load(P/'AUTHENTICATION.json')['files']:
  src=ROOT/r['path']
  if '/generated/closure/' not in str(src) and '/generated/public/' not in str(src):continue
  rel=src.relative_to(P)
  if not src.exists():src=ROOT/'results/source_budget_dose_20261030'/rel
  assert src.exists() and sha(src)==r['sha256'],str(src)
  to=task/rel;to.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,to)
 ext=dest/'results/sparse_reader_dose_20261030';ext.mkdir(parents=True)
 shutil.copyfile(ROOT/'results/sparse_reader_dose_20261030/common740.py',ext/'common740.py')
 gen=task/'generated';(gen/'tmp').mkdir(exist_ok=True);(gen/'cache').mkdir(exist_ok=True)
 e=env();e.update(TMPDIR=str(gen/'tmp'),XDG_CACHE_HOME=str(gen/'cache'),NOITA_DATA_ROOT=str(gen/'public'))
 if (G/'books.json').exists():shutil.copyfile(G/'books.json',gen/'books.json')
 else:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(task/'books747.cjs')],check=True,env=e)
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(task/'gibbs747.cpp'),'-o',str(gen/'gibbs747.dylib')],env=e,check=True)
 # Shift only wall-clock guards. Trial IDs, RNG domains, model and budgets stay
 # frozen. This is not a new experiment or a recovery run.
 code="import sys,datetime;sys.path.insert(0,sys.argv[1]);import common747 as c;c.START=datetime.datetime.now(datetime.timezone.utc);import screen747;screen747.run_screen()"
 subprocess.run([PY,'-c',code,str(task)],env=e,check=True)
 assert load(task/'SCREEN_TABLES.json')==load(P/'SCREEN_TABLES.json')
 assert load(task/'SELECTION.json')==load(P/'SELECTION.json')
 if (G/'screen/packets.jsonl').exists():assert sha(gen/'screen/packets.jsonl')==sha(G/'screen/packets.jsonl')
 save('REPRODUCTION_RESULT.json',dict(status='PASS',tables_identical=True,selection_identical=True,packet_SHA_identical=(G/'screen/packets.jsonl').exists(),output=str(dest.relative_to(ROOT))),dest)
 print(str(dest))
if __name__=='__main__':main()
