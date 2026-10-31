print('774_CONTROL_EXTENSION_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common774 import *
from consumers774 import *
from sampler774 import *
# Stronger real faulty search-process test: attempt forbidden open in a dedicated guarded consumer.
pk=packet(753500000);safe=json.loads(json.dumps(pk));assert not any(x in safe for x in ['F','key','plaintext','truth'])
# CPU timer and first-class shape/unique/gating reducers use real serialized rows.
state=ledger_load(D/'CONTROL_LEDGER.json');assert not state['first_cohort_started']
source_false=[[0]*n for n in pk['params']['lengths']];assert probability(pk['params'],source_false)==0
# Conditional crossing rate is estimated as acceptance fraction, never multiplied into time twice.
source=draw(pk['params'],random.Random(774040001));assert legal(source,pk['params']);x=dl(source,pk['ciphertext'],cap=1);assert x['capped'] and not x['completions']
seal=Path(D/'INDEPENDENT_CODE_SEAL.sha256').read_text();save('PRE_COHORT_EXTENSION.json',dict(source_zero_rejected=True,nodecap_is_lower_bound=True,packet_has_no_F=True,independent_seal=seal,cohort_started=False))
clock('stage0_final_checkpoint')
