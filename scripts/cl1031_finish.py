import sys;sys.dont_write_bytecode=True
"""Close conditional stages, publish the readable report and authenticate bulk."""
from cl1031_common import *
from cl1031_account import account

def main():
 clock('closeout_report_start');ladder=read(R/'LADDER1031.json');assert read(R/'RECOUNT1031.json')['status']=='PASS'
 if not ladder['r_star']:
  reason='Explicit Stage2 rule: 151 letters failed the required five of six, forbidding shorter rungs, Eye contact and fresh gate generation.'
  write(R/'STAGE3_STATUS1031.json',dict(status='NOT_RUN_LADDER_STOP_RULE',eye_reads=0,eye_hashes=0,eye_census_calls=0,reason=reason))
  write(R/'GATE1031.json',dict(status='NOT_RUN_LADDER_STOP_RULE',calls=0,gate_plants_generated=0,reason=reason,owner_rule_unchanged=True))
  write(R/'EYE_RUN1031.json',dict(status='NOT_RUN_LADDER_STOP_RULE',calls=0,keys=0,fitted_parent_calls=0,fitted_null_calls=0,reason=reason))
  write(R/'REQUEST_DRAFT_1031.json',dict(status='UNQUALIFIED_NO_REQUEST',submitted=False,reason=reason,kill_limits='No helper remains; no job submitted.',resume_limits='Do not retune or repeat frozen calls; a new solver needs owner/orchestrator direction and a fresh frozen gate.'))
 account('closeout_report')
 from cl1031_report import main as report
 report()
 files=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()and p.name!='GENERATED_INVENTORY1031.json'];write(G/'GENERATED_INVENTORY1031.json',dict(files=files));write(R/'GENERATED_MANIFEST1031.json',dict(inventory=pin(G/'GENERATED_INVENTORY1031.json'),files=len(files),bytes=sum(x['bytes']for x in files),regeneration='REPRODUCE1031.md; no automatic repetition of completed frozen calls.',dependencies='Python3.12 stdlib, numpy, scipy, Apple clang++ C++17; numerical libraries single-threaded.',helpers_remaining=0));clock('closeout_report_complete')
if __name__=='__main__':main()
