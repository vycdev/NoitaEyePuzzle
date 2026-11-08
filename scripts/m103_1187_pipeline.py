"""Foreground stage orchestration. Every numerical call remains supervised."""
from m103_1187_common import *
def run(script,*args):
 clock('foreground_stage_controller',script=script)
 subprocess.run([PY,'scripts/'+script,*map(str,args)],check=True)
def main():
 # Invoke only after the two-slot refinement controller has returned/reaped.
 run('m103_1187_cribnull_controls.py');run('m103_1187_fullfaults.py');run('m103_1187_select.py')
 run('m103_1187_gate.py',G/'ladder_spec.json');run('m103_1187_stage4.py')
 run('m103_1187_leftover_next.py')
 if read(R/'NEXT_DESIGN1187.json').get('joint_pass'):raise RuntimeError('NEXT_A3_BAR_PASSED: complete its fresh ladder/gate before continuing')
 run('m103_1187_round2_driver.py');run('m103_1187_round2_eye.py');run('m103_1187_finalize.py')
if __name__=='__main__':main()
