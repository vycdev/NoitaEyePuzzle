import tempfile,pathlib,shutil,json,sys
import numpy as np
import finalize
D=pathlib.Path(__file__).parent
p=D/'generated'/'pilot'; assert finalize.finalize(p)['all_arm_pass']=={'32':False,'64':False}
t=D/'generated'/'corruption';shutil.rmtree(t,ignore_errors=True);shutil.copytree(p,t)
rows=json.loads((t/'n32.json').read_text());rows[0]['joint_count']+=1;(t/'n32.json').write_text(json.dumps(rows))
try:finalize.finalize(t);raise AssertionError('accepted count corruption')
except AssertionError as e:
 if str(e)=='accepted count corruption':raise
shutil.copy2(p/'n32.json',t/'n32.json'); data=dict(np.load(t/'n32.npz'));data['de_0'][0,0]=float('nan');np.savez_compressed(t/'n32.npz',**data)
try:finalize.finalize(t);raise AssertionError('accepted nonfinite corruption')
except ValueError:pass
shutil.rmtree(t);print('PASS production finalizer rejects altered count and nonfinite export')
