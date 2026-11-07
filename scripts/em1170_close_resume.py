"""Resume closeout with corrected metadata replay; frozen sources unchanged."""
from em1170_common import *
import em1170_close as close
original_child=close.child
def verified_child(script,args,cap,tag,memory=6*1024**3):
 if script=='scripts/em1170_replay.py':script='scripts/em1170_replay_json.py';tag+='_json'
 return original_child(script,args,cap,tag,memory)
if __name__=='__main__':
 old=G/'logs/final_replay_0.log';mon=G/'logs/final_replay_0.monitor.json';write(R/'REPLAY_TYPE_CORRECTION1170.json',dict(kind='REPLAY_IMPLEMENTATION_CORRECTION',initial_log=pin(old),initial_monitor=pin(mon),reason='The parent-null constructor returns tuple runs; stored JSON reloads them as lists. The frozen replay used Python object equality. The corrected verifier compares the full canonical JSON object, including exact ciphertext and every metadata check.',solver_or_generator_changed=False,frozen_sources_unchanged=True,new_verifier=pin(ROOT/'scripts/em1170_replay_json.py')))
 close.child=verified_child;mapchecks();close.main()
