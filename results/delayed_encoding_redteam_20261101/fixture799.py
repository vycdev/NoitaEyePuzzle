print('799_FIXTURE_ENTRY',flush=True);import faulthandler;faulthandler.enable()
from runtime799 import *
mode=sys.argv[1]
if mode=='normal':print('NORMAL')
elif mode=='exception':raise RuntimeError('intentional lifecycle fixture')
elif mode=='timer':
 before=time.process_time();signal.signal(signal.SIGPROF,lambda a,b:sys.exit(73));signal.setitimer(signal.ITIMER_PROF,.25)
 value=0
 while True:value=(value+1)%999983
elif mode=='stall' or mode=='leaf':
 save('generated/'+mode+'_ready.json',dict(cpu=time.process_time(),ready=True,pid=os.getpid(),utc=time.time()))
 time.sleep(120)
elif mode=='tree':
 code="print('799_NESTED_BOOT',flush=True);import faulthandler;faulthandler.enable();import sys,runpy;sys.path.insert(0,'results/delayed_encoding_redteam_20261101');sys.argv=['results/key_selected_return_20261031/boot754.py','results/delayed_encoding_redteam_20261101/fixture799.py','leaf'];runpy.run_path(sys.argv[0],run_name='__main__')"
 run(['/Users/vycdev/eyeloop/venv/bin/python','-I','-S','-B','-c',code],130)
