print('776_SHORT_RUN_WITNESS_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from reference776 import *
clock('late_short_run_witness_before');folder=G/'main/R_6_3';choice=None
for wanted in [[20,31],[20,31,33]]:
 for q in rows(folder/'hits.jsonl'):
  if q['mask']==2 and q['S']==wanted:choice=q;break
 if choice:break
assert choice is not None;k=next(itertools.islice(rows(folder/'keys.jsonl'),choice['index'],choice['index']+1))['key'];n=Native(k);a,b=choice['left'],choice['right'];ca=n.reference759(a);cb=n.reference759(b);assert ca==n.encode(a)==inverse(n,a)and cb==n.encode(b)==inverse(n,b);assert scan(ca,cb,load(P/'PROTOCOL.json')['masks'][1])[0];assert a[31]!=b[31]and ca[31]!=cb[31]and ca[32]!=cb[32]and ca[33]!=cb[33]and ca[34]==cb[34]
save('SHORT_RUN_WITNESS.json',dict(status='LATE_DESCRIPTIVE_PASS',trial=choice['trial'],key_index=choice['index'],key_hash=digest(k),source_S=choice['S'],left=a,right=b,left_cipher=ca,right_cipher=cb,return_clock=34,changed_clock=31,lag=3,physical759_reencryption=True,independent_inverse=True,scope='Synthetic legal witness, selected after the main count and carrying zero weight. The clean-prefix isolated-fork theorem does not restart automatically after an earlier divergence. A later unequal run shorter than4 does not certify tied plaintext. No Eye plaintext is inferred.'))
clock('late_short_run_witness_checkpoint')
