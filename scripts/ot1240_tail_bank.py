"""Single-card tail with complete immutable BANK opening eligibility screens."""
import ot1240_tail as tail
import ot1240_stage0 as source
from ot1240_bank_parity import bank_trees
from ot1240_run import *

def freeze(round_number,rungs=('OT12','20','0')):
 tail.freeze_tail(round_number,rungs);name='TAIL'+str(round_number);f=read(R/(name+'_FREEZE1240.json'));f.update(sampler=pin(Path(__file__)),bank_sampler=pin(ROOT/'scripts/ot1240_bank_parity.py'),bank_precheck=pin(R/'BANK_PARITY_PRECHECK1240.json'),full_BANK_eligibility=True,actual_authorization=False,note='Synthetic tail development only. Complete bank screens first enter round5 as the sole source-framing change. Later rounds keep the same sampler. No fresh actual gate or Eye fit is authorized by a tail development result.');dump(name+'_FREEZE1240',f);checkpoint(name+' full bank sampler freeze before plants')

if __name__=='__main__':
 if sys.argv[1]=='build':tail.build(int(sys.argv[2]),sys.argv[3])
 elif sys.argv[1]=='freeze':freeze(int(sys.argv[2]),tuple(sys.argv[3].split(','))if len(sys.argv)>3 else('OT12','20','0'))
 elif sys.argv[1]=='stage':source.trees=bank_trees;stage('TAIL'+sys.argv[2],'solver_single'+sys.argv[2])
