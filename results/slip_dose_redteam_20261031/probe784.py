print('784_PROBE_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import adapter784,importlib
importlib.reload(adapter784)
from adapter784 import *
own=sb3l_plan();old=T.plan780('SB3L',3)
write(D/'PLAN_DIFFERENCES.json',{'own_only':sorted(set(map(tuple,own['sites']))-set(map(tuple,old['sites']))),'old_only':sorted(set(map(tuple,old['sites']))-set(map(tuple,own['sites']))),'own_losses':own['loss'],'old_losses':old['loss'],'own_windows':own['windows'],'old_windows':T.FA.WINDOWS,'own_tree':__import__('independent784').TREE,'old_tree':T.S.TREE,'own_map':own['mapedges'],'old_map':T.BASE_MAP+T.FA.added(3)})
write(D/'ADAPTER_PROBE.json',{'utc':utc(),'books':[(b['book'],b['language'],len(b['alphabet'])) for b in T.S.books()]})
checkpoint('adapter_probe')
