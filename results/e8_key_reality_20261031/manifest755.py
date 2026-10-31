import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common755 import *
import platform,scipy
if __name__=='__main__':
 clock('final_manifest_before');files=[]
 for p in sorted(G.rglob('*')):
  if p.is_file():
   h=hashlib.sha256()
   with p.open('rb') as f:
    for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
   files.append({'path':str(p.relative_to(ROOT)),'bytes':p.stat().st_size,'sha256':h.hexdigest()})
 save('GENERATED_MANIFEST.json',{'files':files,'bytes':sum(r['bytes'] for r in files),'reproduction':'REPRODUCE.md','scope':'owned755 generated only, after all canonical rebuilds'})
 nodev=subprocess.check_output(['node','--version'],text=True).strip();save('ENVIRONMENT.json',{'python':sys.version,'interpreter':sys.executable,'numpy':np.__version__,'scipy':scipy.__version__,'node':nodev,'machine':platform.machine(),'platform':platform.system(),'threads':{k:os.environ.get(k) for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE']},'temp':os.environ['TMPDIR'],'cache':os.environ['XDG_CACHE_HOME'],'bootstrap':'unedited boot754.py with absolute Python -I -S -B'})
 clock('final_manifest_checkpoint');print('MANIFEST_DONE',len(files),sum(r['bytes'] for r in files),flush=True)
