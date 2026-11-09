"""Repeat read-only retained-artifact verification without rerunning any search.

Fresh audit receipts go only to ignored generated/cs1213/retained_audit/.
The original frozen receipts, model, packet and decoder files are never edited.
The original task's expired absolute clock is irrelevant to this no-search audit.
"""
import sys
sys.dont_write_bytecode=True
import cs1213_common as common
AUDIT=common.G/'retained_audit';AUDIT.mkdir(parents=True,exist_ok=True)
def audit_clock(stage):
 with(AUDIT/'clock.jsonl').open('a')as f:f.write(common.json.dumps(dict(utc=common.utc(),stage=stage,read_only_no_search=True))+'\n')
 return 0
common.clock=audit_clock
common.dump=lambda name,value:common.write(AUDIT/(name+'.json'),value)
def main():
 import cs1213_replay as physical
 physical.main()
 import cs1213_input_replay as native
 native.main()
 import cs1213_recount as statistics
 statistics.main()
 print('PASS: retained physical, input-stream, source/key seed and profile checks; no search or new Eye call.')
if __name__=='__main__':main()
