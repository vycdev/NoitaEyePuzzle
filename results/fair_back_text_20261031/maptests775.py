print('775_MAP_TEST_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import os,pathlib
D=pathlib.Path(__file__).resolve().parent
os.environ.update(TMPDIR=str(D/'generated/tmp'),XDG_CACHE_HOME=str(D/'generated/cache'),UV_THREADPOOL_SIZE='1')
os.execvp('node',['node','--single-threaded','--v8-pool-size=1',str(D.parents[1]/'tests/test_research_map.cjs')])
