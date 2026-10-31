print('782_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,os,pathlib,importlib,signal
D=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(D))
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
os.environ.update(TMPDIR=str(D/'generated/tmp'),XDG_CACHE_HOME=str(D/'generated/cache'),EDIT_NAMESPACE='782000000')
m=importlib.import_module(sys.argv[1]);getattr(m,sys.argv[2])(*sys.argv[3:])
