print('787_STANDALONE_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,runpy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));sys.argv=sys.argv[1:];runpy.run_path(sys.argv[0],run_name='__main__')
