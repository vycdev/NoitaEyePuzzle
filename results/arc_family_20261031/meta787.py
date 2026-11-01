print('787_META_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from common787 import *
import runpy,signal
def run():
 checkpoint('delivery_map_before');sys.argv=[str(ROOT/'scripts/build_research_map.py')];runpy.run_path(sys.argv[0],run_name='__main__')
 signal.alarm(0);signal.setitimer(signal.ITIMER_REAL,0)
 with(G/'map_test.log').open('wb')as f:
  rc=subprocess.run([str(G/'watch787'),'map_tests','120',str(D/'nodeexec787.py'),str(ROOT/'tests/test_research_map.cjs')],stdin=subprocess.PIPE,stdout=f,stderr=subprocess.STDOUT).returncode
 assert rc==0,(G/'map_test.log').read_text();write(D/'DELIVERY_MAP_CHECK.json',dict(build_research_map=True,test_research_map=True,log=(G/'map_test.log').read_text()));checkpoint('delivery_map_complete')
if __name__=='__main__':run()
