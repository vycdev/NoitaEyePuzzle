"""Close the false Eye-OPEN condition without creating a recovery gate."""
from m91w1117_common import *
def main():
 clock('stage4_before');c=read(R/'EYE_CENSUS1117.json');assert c['status']=='COMPLETE'
 assert not c['OPEN'],'An Eye-OPEN recipe requires the fresh four-plant/four-null gate before any Eye decode.'
 write(R/'STAGE4_DISPOSITION1117.json',dict(status='COMPLETED_FALSE_CONDITION_NO_EYE_OPEN_RECIPE',Eye_OPEN=[],fresh_owner_gates=0,owner_gate_passes=0,Eye_decodes=0,readable_Eye_text=False,REQUEST_DRAFT_1117_READY=False,reason='Every authorized POWERED recipe completed with zero legal Eye keys; no recipe satisfies the Eye-OPEN prerequisite for Stage4. GRAY_JUMP was unpowered and its Eye data was not tested. No fresh gate or Eye decode is authorized or needed in this branch. No capped census exists for a long-job extrapolation.',owner_gate='98% plus proven equivalence unchanged; no new gate credit.'))
 clock('stage4_complete',gates=0,Eye_decodes=0);checkpoint('stage4 close no-OPEN gate and decode branch')
if __name__=='__main__':main()
