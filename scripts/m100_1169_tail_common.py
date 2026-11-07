"""Storage-only adapter for the frozen1059/1078 tail driver."""
from m100_1169_common import *
import copy,shutil,ctypes as C
TAIL=ROOT/'results/m69run_1059_20261105'
R=ROOT/'results/marathon100_1169_20261107'
G=ROOT/'generated/m100_1169/tail_driver'
G.mkdir(parents=True,exist_ok=True)
def environment():
    for p in ('tmp','cache'): (G/p).mkdir(parents=True,exist_ok=True)
    for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):os.environ[k]='1'
    os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(canon(x).encode()).hexdigest()
