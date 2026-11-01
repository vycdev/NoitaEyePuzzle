print('788_META_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common788 import *
import runpy
def run():
 checkpoint('delivery_map_before');sys.argv=[str(ROOT/'scripts/build_research_map.py')];runpy.run_path(sys.argv[0],run_name='__main__')
 with(G/'map_test.log').open('wb')as f:rc=subprocess.run([str(G/'watch788'),'map_tests','120',str(D/'nodeexec788.py'),str(ROOT/'tests/test_research_map.cjs')],stdin=subprocess.PIPE,stdout=f,stderr=subprocess.STDOUT).returncode
 assert rc==0,(G/'map_test.log').read_text();write(D/'DELIVERY_MAP_CHECK.json',dict(build_research_map=True,test_research_map=True,log=(G/'map_test.log').read_text()));checkpoint('delivery_map_complete')
if __name__=='__main__':run()
