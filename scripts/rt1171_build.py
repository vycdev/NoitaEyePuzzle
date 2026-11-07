"""Build owned single-thread puzzle binaries with repository-local temporary files."""
from rt1171_common import *
import shutil
os.environ['CLANG_MODULE_CACHE_PATH']=str(G/'cache/clang')
clock('owned_build_start')
rows=[]
for name in sys.argv[1:] or ['x','y','yfix','census']:
 assert name in('x','y','yfix','census')
 out=G/f'rt1171_{name}';src=ROOT/f'scripts/rt1171_{name}.cpp';log=G/'tmp'/f'build_{name}.log'
 before=pin(out)if out.exists()else None
 if before:
  dest=G/f'build_archive/{name}_{before["sha256"][:12]}'
  dest.parent.mkdir(parents=True,exist_ok=True)
  if not dest.exists():shutil.copyfile(out,dest)
 with log.open('w')as f:p=subprocess.run(['clang++','-std=c++20','-O3','-DNDEBUG',str(src),'-o',str(out)],stdout=f,stderr=subprocess.STDOUT)
 assert p.returncode==0,log.read_text();rows.append(dict(source=pin(src),binary=pin(out),before=before,log=pin(log),temporary_directory=str(G/'tmp')))
write(R/'BUILD1171.json',dict(status='PASS',rows=rows,initial_build_caveat='The initial native build commands inherited the shell TMPDIR rather than explicitly overriding it. Their transient compiler placement was not audited. Subsequent builds use this script with repository-local TMPDIR/TMP/TEMP/cache. All retained outputs are owned and local.'))
clock('owned_build_complete')
