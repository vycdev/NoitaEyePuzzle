"""Real production entry guards, exercised without any R call or Eye open."""
from bp1206_common import *
from bp1206_job import Job
import types
f=read(R/'LONG_DECODER_FREEZE1206.json');forbidden={(r/f['Eye']['cache']).resolve()for r in [ROOT,Path('/Users/vycdev/code/NoitaEyePuzzle-lane3'),Path('/Users/vycdev/code/NoitaEyePuzzle-longjob-m1family_1200')]};attempts=[]
def audit(event,args):
 if event=='open'and isinstance(args[0],(str,bytes,os.PathLike))and Path(os.fsdecode(args[0])).resolve()in forbidden:
  attempts.append(str(args[0]));raise AssertionError('PRODUCTION_GUARD_EYE_OPEN_FORBIDDEN')
sys.addaudithook(audit)
args=types.SimpleNamespace(smoke=False,freeze=R/'LONG_DECODER_FREEZE1206.json',state=G/('preflight_good_'+pin(R/'LONG_DECODER_FREEZE1206.json')['sha256'][:12]));j=Job(args);assert not j.s['completed']and not j.s['active']
for cfg in f['designs']:
 j.s['designs'][cfg['name']]=dict(gate=dict(status='FAIL',test_only=True))
 try:j.eye(cfg)
 except AssertionError:pass
 else:raise AssertionError('NonPASS gate reached Eye path')
bad=read(R/'LONG_DECODER_FREEZE1206.json');bad['engine']=bad['engine']|dict(sha256='0'*64);bp=G/'preflight_bad_freeze.json';write(bp,bad)
try:Job(types.SimpleNamespace(smoke=False,freeze=bp,state=G/('preflight_bad_'+pin(R/'LONG_DECODER_FREEZE1206.json')['sha256'][:12])))
except AssertionError as e:assert 'FROZEN_PIN_DRIFT'in str(e)
else:raise AssertionError('Mismatched engine pin was accepted')
assert not attempts
j.save('guard_only_no_search');dump('PRODUCTION_GUARDS1206',dict(status='PASS',published_freeze_constructor=True,nonPASS_designs_blocked=len(f['designs']),altered_engine_pin_refused=True,Eye_open_attempts=0,Eye_imports=0,R_calls=0,owner_gate_credit=False))
print('PRODUCTION GUARDS PASS;0Rcalls/0Eyeopens',flush=True)
