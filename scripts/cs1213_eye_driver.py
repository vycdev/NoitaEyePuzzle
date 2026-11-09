"""One frozen Eye R or exact-legality entry; immutable report-only scorer."""
from cs1213_common import *
from cs1213_campaign import eye
import cs1213_readability as judge
if __name__=='__main__':
 before=pin(G/'lm27.npy');receipt=pin(R/'READABILITY1213.json');judge.model();assert pin(G/'lm27.npy')==before and pin(R/'READABILITY1213.json')==receipt
 print(eye(sys.argv[1],'--continue-after-inspection'in sys.argv),flush=True)
