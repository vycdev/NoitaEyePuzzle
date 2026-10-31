print('776_STATUS_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common776 import *
for m in PRIMARY:
 p=G/'main'/m/'cell_result.json'
 if p.exists():
  q=load(p);print(canon({m:{i:{k:v for k,v in x.items()if k in ['S','hits','trials','keys','rate','cluster95','top_one_percent_key_hit_share']}for i,x in q.items()}}),flush=True)
