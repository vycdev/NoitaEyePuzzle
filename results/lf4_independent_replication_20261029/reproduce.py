"""Run one regeneration route in a fresh owned directory without touching receipts."""
import os,sys,time
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
sys.dont_write_bytecode=True
import regenerate,regenerate_aux,rebuild_tables
start=time.monotonic()
def own_clock(stage,reserve=0):
 if time.monotonic()-start+reserve>=10800:raise RuntimeError('reproduction three-hour cap/reserve')
mode,tag=sys.argv[1:3];module={'main':regenerate,'aux':regenerate_aux,'tables':rebuild_tables}[mode];module.clock=own_clock
sys.argv=[sys.argv[0],tag];module.main()
