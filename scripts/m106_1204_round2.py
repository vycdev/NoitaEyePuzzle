"""Prospective second proposal round: fixed prefix-derived clocks, no M1."""
from m106_1204_models import *
from m106_1204_stage1 import nonalias

def freeze():
 clock('round2_proposal_before');ds=designs(2)
 assert not read(R/'ADMISSION1204_R1.json')['admitted']
 dump('DESIGNS1204_R2',dict(utc=utc(),frozen_before_new_plants=True,designs=ds,proposed=4,exact_new=0,extensions=4,reason='All twelve first-round designs fail joint target bands. No49-cell fallback probe certificate yet exists, so no Eye fallback is authorized. Use the requested second proposal round.',mechanism='Deterministic prefix-derived finite state freezes after emitting cell23. No hidden state-table key: tau[state]=state is part of public rule, not a supplied hint. Same full AF menu, A27, body resets, common83!naming and post49charts. These explicitly extend JOINTFIT1190 proposed prefix-latch direction; no new broad mechanism credit. State is retained at28/36/copy starts, allowing the already shared first24symbols to determine clock equality.',state_rules={'PFXCOUNT7':'s=(s+isvowel(a))mod7','PFXHASH7':'s=(3s+class(a)+1)mod7,classesvowel/consonant/space','PFXORDER11':'s=(3s+a+1)mod11,A27indexa','PFXWORD7':'sum(a+1)mod7onlyatwordinitialpositions;wordboundaryflagmaintained'},counting='Clock key bits0; all paid AF/naming bits retained. Nominal expected iid tuples at255 remain above1; no measured flexibility claim.',admission='Unchanged ADMISSION_PROTOCOL1204 joint>=10/200 inbothlanguages,power,1200columnruleandphysicalscreenorder. New seeds and fourbook panels; no band tuning.',Eye_bytes_read=False))
 dump('NONALIAS1204_R2',dict(status='PASS',rows=[nonalias(d)for d in ds]));checkpoint('second proposal round freeze four deterministic prefix clocks')
if __name__=='__main__':freeze()
