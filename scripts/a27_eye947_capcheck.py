"""Synthetic interrupted-search fixture: preserve a valid hit, never claim exhaustion.
The test double emits one independently verified key then caps the first shard.
This is not an exhaustive search or gate; it uses an already graded stand-in text.
"""
import a27_eye947_eye as eye
from a27_eye947_common import *
from a27_speed946_common import sample,digest
from a27_speed946_collect import physical
from a27_eye947_recount import search_audit

def main():
 checkpoint('stage2_capcheck_before');started=time.monotonic();own.operation_start=started
 truth=read(G/'standin_B3_0/TRUTH.json');pt=truth['plaintext'];key=sample(27,947030001);key['w'][:2]=[0,0];ct=physical(pt,key,'B3');real=eye.Engine
 class Interrupted:
  def __init__(self):self.engine=real()
  def labels(self,*args):return self.engine.labels(*args)
  def search(self,inp,rule,fixed,lo,hi,cap):
   assert fixed==[0,0,-1,-1,-1,-1]and hi>=1
   return dict(seconds=0.,expected_words=hi,lo=lo,hi=hi,stats=dict(tested=1,capped=1,complete_legal=1),hits=[dict(key=key,plaintext=pt)],depths={'1027':1})
 eye.Engine=Interrupted
 try:result=eye.search('B3',ct,G/'cap_retention_control')
 finally:eye.Engine=real
 audit=search_audit(G/'cap_retention_control','B3');assert not result['complete']and result['accepted_keys']==1 and result['chunks']==0 and result['tested_words']==1 and audit['physical_reencrypt_keys']==1
 save(R/'CAP_CONTROL.json',dict(label='PASS',seed=947030001,first_two_keyword_symbols_forced_zero=True,synthetic_interrupted_test_double=True,not_a_gate_or_search_claim=True,accepted_key_preserved=True,complete=False,independent_physical_characters=1027,audit=audit,raw_eye_access=False,output_sha256=sha(G/'cap_retention_control/OUTPUT.json')));charge('stage2_capcheck',time.monotonic()-started);checkpoint('stage2_capcheck_after')
if __name__=='__main__':
 import a27_eye947_common as own
 main()
