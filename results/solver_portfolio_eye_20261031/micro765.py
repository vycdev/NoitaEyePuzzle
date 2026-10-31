print('765_MICRO_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from count765 import small,save,clock
clock('stage0_mux_counter_before');r=small(7,3,1,765330007);save('COUNTER_CONTROL.json',dict(status='PASS',row=r));clock('stage0_mux_counter_checkpoint')
