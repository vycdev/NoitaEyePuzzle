print('769_UNCAPPED_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from base769 import *
clock('stage1_uncapped_start');B.native();lib=C.CDLL(str(G/'uncapped769.dylib'));lib.algebra.argtypes=[C.c_void_p]*4
selection=read(D/'SAVED_SELECTION.json')['strata'];want={}
for k,ts in selection.items():
 if k.split('/')[-1]in['RUN5','nonRUN5']:
  for t in ts:want.setdefault((t,k.split('/')[0]),[]).append(k)
vals=collections.defaultdict(list);seen=set()
for q in rows(P766/'generated/main/packets.jsonl'):
 key=q['trial'],q['id']
 if key not in want:continue
 seen.add(key);a,hs,n=R.detect(q['S']);out=(C.c_int64*8)();lib.algebra(a,hs,n,out);z=list(map(int,out));assert z[0]==n
 for k in want[key]:vals[k].append(dict(count=z[2],status='UNKNOWN'if z[3]==2 else'EXACT',nodes=z[7]))
assert seen==set(want)
save('UNCAPPED_CLOSURES.json',dict(status='DESCRIPTIVE',method='same frozen cycle definition, threshold69 disabled;200million-node safety cap; UNKNOWN retained, not a count',cells={k:dict(n=len(v),unknown=sum(x['status']=='UNKNOWN'for x in v),uncapped=describe([x['count']for x in v if x['status']=='EXACT']),max_nodes=max(x['nodes']for x in v))for k,v in vals.items()}));clock('stage1_uncapped_complete')
