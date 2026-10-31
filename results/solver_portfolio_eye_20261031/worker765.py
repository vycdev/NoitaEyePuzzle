print('765_PRODUCTION_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from core765 import run
assert len(sys.argv)==7
run(int(sys.argv[1]),sys.argv[2],float(sys.argv[3]),sys.argv[4],sys.argv[5],sys.argv[6])
