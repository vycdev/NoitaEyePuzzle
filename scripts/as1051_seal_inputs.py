"""Supplementary ciphertext-only score-vector commitment, before grading."""
from as1051_common import *
clock('stage2_score_vector_seal')
assert not(R/'PILOT1051.json').exists(),'score vectors must be sealed before grading'
cases=read(R/'PILOT_INPUT_SEAL1051.json')['cases'];rows=[]
for case in cases:
 order=Path(case['prior']['path']);assert sha(order)==case['prior']['sha256']
 score=G/f'inputs/{case["name"]}_scores.json';x=read(score)
 assert len(x['scores'])==729 and sorted(x['order'])==list(range(729))
 assert list(map(int,order.read_text().split()))==x['order']
 assert x['order']==sorted(range(729),key=lambda i:(-x['scores'][i],i))
 rows.append(dict(case=case['name'],score=pin(score),order=case['prior']))
write(R/'PILOT_SCORE_INPUT_SEAL1051.json',dict(status='SEALED_BEFORE_ANY_PILOT_GRADE',utc=dt.datetime.now(dt.timezone.utc).isoformat(),inputs=rows,answer_files_opened=False,solver_settings_changed=False))
