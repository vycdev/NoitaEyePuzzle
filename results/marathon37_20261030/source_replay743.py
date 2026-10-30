from common743 import *
from study743 import sourcecheck
import subprocess
def run():
 clock('all_source_seed_replay_before');subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'source_replay743.cjs')],check=True,env=env())
 ids=load(P/'PROTOCOL.json')['source_trials'][:8];saved=[r for r in stream(G/'source_audit.jsonl') if r['trial'] in ids];regenerated=list(stream(G/'source_all_laws_eight_seed_replay.jsonl'));assert regenerated==saved
 for r in regenerated:sourcecheck({'pt':r['pt'],'source_provenance':r['provenance'],'key':{'read':list(range(r['A']))}})
 save('SOURCE_REGENERATION.json',{'status':'PASS','distinct_balanced_seed_blocks':ids,'EN':4,'FI':4,'laws_per_block':13,'full_objects_equal':len(regenerated),'all_sources_opening_tree_alphabet_provenance_rechecked':True,'cipher_calls':0,'codec_throwing_trap':True,'packets':pin(G/'source_all_laws_eight_seed_replay.jsonl')});clock('all_source_seed_replay_checkpoint')
if __name__=='__main__':run()
