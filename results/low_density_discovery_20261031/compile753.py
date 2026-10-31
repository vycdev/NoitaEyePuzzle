print('CONTROLLER_ENTRY_753',flush=True)
import faulthandler
faulthandler.enable();faulthandler.dump_traceback_later(45,repeat=True)
import signal
faulthandler.cancel_dump_traceback_later();faulthandler.register(signal.SIGALRM,all_threads=True);signal.setitimer(signal.ITIMER_REAL,45,45)
from runtime749 import *
rows=[]
for p in ROOT.glob('*.py'):
 compile(p.read_text(),str(p),'exec');rows.append(dict(file=p.name,sha256=digest(p)))
save('DELIVERY_COMPILE.json',dict(status='PASS',rows=rows,checkpoint=clock('delivery_compile_checkpoint')))
print('ALL OWNED PYTHON COMPILES',flush=True)
