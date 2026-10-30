"""Step741 one-worker clock, frozen order and pinned739 integration."""
import os,sys
sys.dont_write_bytecode=True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1'
import common739 as C
from common739 import *
START=dt.datetime.fromisoformat('2026-10-30T17:56:15+00:00');CAP=12600;RESERVE=1500
ARMS=[f'FRAME_PRODUCT_m{x}' for x in (1,2,3,5,8,12,'A')]+[f'DEBT_CHART_k{k}' for k in (2,4,8)]
ORDER=['K0',*[x for a in ARMS for x in (a,a+'_NULL')],'K0_NULL','R_6_1','R_6_3','K0_INDEPENDENT']
def env():
 e=os.environ.copy();e.update(PYTHONDONTWRITEBYTECODE='1',EDIT_NAMESPACE='741000000',NOITA_DATA_ROOT=str(G/'public'),TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'));return e
C.START=START;C.CAP=CAP;C.RESERVE=RESERVE;C.ARMS=ARMS;C.ORDER=ORDER;C.env=env
EYE=[4/144,11/144,17/288,34/576,17/1152]
BINS=((0,4),(4,8),(8,16),(16,32),(32,64))
