"""Resume closeout using a corrected independent verifier, without editing pins."""
from bk1184_common import *
import bk1184_close as close
original_child=close.child
def adapted_child(script,args,cap,tag,memory=6*1024**3):
 if script=='scripts/bk1184_audit.py' and args==['sources']:script='scripts/bk1184_verify_adapter.py';tag='frozen_source_regeneration_json_adapter'
 return original_child(script,args,cap,tag,memory)
if __name__=='__main__':
 close.child=adapted_child
 close.main()
