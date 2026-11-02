"""Supplementary frozen-threshold regression, separate from the 23 fresh packets."""
from b2_redteam937_common import *
from b2_redteam937_model import physical
import random
t=time.monotonic();stage('3_BOUNDARY_START')
path=R/'BOUNDARY_FREEZE.md'
assert not path.exists()
path.write_text('''# Supplementary numerical boundary audit

This protocol is fixed before computing this diagnostic. The 23-packet fresh
suite and RED_TEAM.md stay unchanged. Read only the historical public synthetic
904 calibration_packets.jsonl; select the A27 NATURAL packet with minimum saved
four-gram score, breaking ties by index. Recompute unchanged frozen A27 v3 on
its complete text. Encode it with the new independent physical model under
Random(937040001), the ordinary six-symbol B2 law. Compare the unchanged918
pruned eval898 result against independent legal physical decode and the final
complete-text v3 oracle. No prefix oracle, source or threshold tuning. This is
a retrospective threshold regression, not a fresh recovery gate or additional
independent sample. Any oracle-accepted candidate lost by the prefix evaluator
is PRUNE_UNSOUND, including binary floating-point summation differences. If the
packet fails v3 or the evaluator retains it, report that exact outcome without
replacement. No full search is needed for a concrete one-key pruning witness.
''')
e=provision();p=ROOT/'results/small_key_gate2_20261102/generated/calibration_packets.jsonl';selected=None
for line in p.open():
 x=readline=__import__('json').loads(line);r=x['row']
 if r['A']==27 and r['kind']=='NATURAL' and (selected is None or (r['score'],r['index'])<(selected['row']['score'],selected['row']['index'])):selected=x
assert selected is not None
pt=selected['packet']['plaintext'];f=e.features_v3(pt,27);accepted=e.accepts_v3(f,e.RULE,27);rng=random.Random(937040001);k=dict(A=27,w=[rng.randrange(27) for _ in range(6)],mul=rng.randrange(1,83),off=rng.randrange(83));cipher=physical(pt,k)
assert physical(cipher,k,True)==pt
n=e.Native();z=n.evaluate(cipher,k)
lost=accepted and not z['legal']
write(G/'boundary_witness.json',dict(plaintext=pt,key=k,ciphertext=cipher,features=f,production=z))
write(R/'BOUNDARY.json',dict(label='PRUNE_UNSOUND' if lost else 'ENGINE_AGREES',historical_calibration_row=selected['row'],final_oracle_accepts=accepted,final_score=f['score'],production_retains=z['legal'],production_score=z['score'],production_matched=z['matched'],witness_sha256=sha(G/'boundary_witness.json'),freeze_sha256=sha(path),seconds=time.monotonic()-t))
charge('3_supplementary_boundary_audit',time.monotonic()-t);stage('3_BOUNDARY_CHECKPOINT',label='PRUNE_UNSOUND' if lost else 'ENGINE_AGREES')
