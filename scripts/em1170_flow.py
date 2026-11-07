"""Continue the owner-directed stages after the exposed pilot has finished."""
from em1170_common import *
def execute(script,*args):
 clock('flow_stage_before',script=script,args=args);subprocess.run([PY,'scripts/'+script,*args],check=True)
def main():
 assert (R/'PILOT1170.json').exists() and 'R_rows' in read(R/'PILOT1170.json')
 execute('em1170_preplant.py');execute('em1170_ladder.py','freeze');execute('em1170_ladder.py','run');execute('em1170_gate.py');execute('em1170_stage4.py')
 if (R/'FREEZE1170.json').exists():
  execute('em1170_eye.py')
  if (R/'READABLE_ALERT1170.json').exists():return
 else:execute('em1170_fallback.py');execute('em1170_eye.py')
 execute('em1170_close.py')
if __name__=='__main__':main()
