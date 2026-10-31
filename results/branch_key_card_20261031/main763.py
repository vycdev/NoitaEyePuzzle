print('MAIN763',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
import stages763 as T
from stages763 import *
original_clock=T.clock;started=None
def bounded(stage,**kw):
 global started
 if stage=='main_start':started=time.monotonic()
 if stage=='main_progress'and started is not None and time.monotonic()-started>2640:raise TimeoutError('Stage3 cumulative60-minute cap; retired main charged900s; fresh draw cap2640s plus60s cleanup')
 return original_clock(stage,**kw)
T.clock=bounded
try:T.main()
except TimeoutError as e:
 s=state();s['complete']=False;seal_state(s);rr=list(stream(G/'main/rows.jsonl'));save('MAIN_TABLES.json',tables(rr));save('MAIN_INCOMPLETE.json',dict(blocker=str(e),rows=len(rr),trials=len({r['trial']for r in rr})));save('MAP_VERDICT.json',finalizer(load(P/'MAIN_TABLES.json')))
