"""No packet reads in missing-clearance, missing-pass or unpushed-protocol checks."""
from m66_968_common import *
import m66_968_campaign as C

def main():
 rows=[];packet=ROOT/read(R/'PINS.json')['packet_path'];old=Path.read_bytes
 def guard(self):
  assert self!=packet,'FORBIDDEN_PREMATURE_EYE_PACKET_READ'
  return old(self)
 Path.read_bytes=guard
 try:
  for m in __import__('m66_968_models').IDS:
   try:C.freeze_gate(m)
   except AssertionError as e:rows.append(dict(test='no_clearance_'+m,blocked=True,reason=str(e),packet_not_read=True))
   else:raise AssertionError('MISSING_CLEARANCE_NOT_BLOCKED')
  try:C.eye_freeze()
  except AssertionError as e:rows.append(dict(test='no_gate_eye_freeze',blocked=True,reason=str(e),packet_not_read=True))
  else:raise AssertionError('NO_GATE_EYE_NOT_BLOCKED')
 finally:Path.read_bytes=old
 assert not(R/'EYE_ACCESS.json').exists()
 write(R/'BARRIER_CHECK.json',dict(rows=rows,all_blocked=True,no_actual_packet_access=True,scope='Current external-clearance barrier; later successful gate/Eye coordinator is unexercised until fresh gate cases are authorized. No synthetic marker is mistaken for a real Eye input.'))
if __name__=='__main__':main()
