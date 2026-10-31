print('765_ORACLE_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,json
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from core765 import run
spec=Path(sys.argv[7]).resolve();assert spec.is_relative_to(D/'generated/oracle')
run(int(sys.argv[1]),sys.argv[2],float(sys.argv[3]),sys.argv[4],sys.argv[5],sys.argv[6],json.loads(spec.read_text())['assign'])
