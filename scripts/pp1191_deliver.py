"""Resume unchanged closeout using the verification-only path-version adapter."""
from pp1191_common import *
import pp1191_close as original
old_child=original.child
def verify_child(script,args,cap,tag,memory=6*1024**3):
 if script=='scripts/pp1191_audit.py' and args==['sources']:
  return old_child('scripts/pp1191_regen_adapter.py',[],cap,tag+'_adapter',memory)
 return old_child(script,args,cap,tag,memory)
if __name__=='__main__':
 write(R/'VERIFY_ADAPTER1191.json',dict(original_verifier=pin(ROOT/'scripts/pp1191_audit.py'),original_closeout=pin(ROOT/'scripts/pp1191_close.py'),adapter=pin(ROOT/'scripts/pp1191_regen_adapter.py'),dispatcher=pin(ROOT/'scripts/pp1191_deliver.py'),failed_receipt=pin(G/'logs/final_source_regeneration_0.monitor.json'),scope='Verification-only correction of ancillary null-packet path version collision; all frozen science code, actual solver inputs, outputs, budgets and grades remain unchanged.'))
 original.child=verify_child;original.main()
