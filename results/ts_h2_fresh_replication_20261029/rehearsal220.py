import json,sys,copy,subprocess
from pathlib import Path
from study220 import check,score,save,records,G,P
from inference220 import test,outcome
from validation220 import subset_tail,windows
src=Path('/Users/vycdev/code/NoitaEyePuzzle-lane13/results/ts_frame_capability_valid_screen_20261029/generated/attempt209/pilot_packets.jsonl')
trials=[205020000,205020003,205020001,205020004,205020002,205020005,205020009,205020006]
packets=[q for q in records(src) if q['trial'] in trials and q['h'] in (2,4) and not q['control']]
assert len(packets)==16
for q in packets:
 check(q);s=score(q);assert s['S2']==q['values']['S2'];windows(q)
assert test([0]*32)['p']==1
assert subset_tail([0,0,2,-2,5])==(test([0,0,2,-2,5])['numerator'],2**5)
assert outcome([10]*32,[4]*6) and not outcome([0]*32,[4]*6) and not outcome([10]*32,[3,4,4,4,4,4]) and not outcome([10]*32,[4]*6,False) and not outcome([10]*32,[4]*6,True,1)
bad=copy.deepcopy(packets[0]);bad['S'][0][0]=(bad['S'][0][0]+1)%83
try:check(bad)
except (AssertionError,ValueError):pass
else:raise AssertionError('corruption accepted')
# Replay the shared structure detector on authentic packets before any new sample.
small=G/'rehearsal_input.jsonl';small.write_text('\n'.join(json.dumps(q) for q in packets[:2])+'\n')
out=G/'rehearsal_detection.jsonl';subprocess.run(['node',str(P/'detect220.cjs'),str(small),str(out)],check=True)
for old,new in zip(packets[:2],records(out)):assert old['H']==new['H'] and old['values']==new['values']
# All six positive/negative hit conventions, including UNKNOWN closure.
sys.path.insert(0,'/Users/vycdev/code/NoitaEyePuzzle-lane2/scripts')
import marathon8b_card_20261029 as C
assert list(C.THRESHOLDS)==['passages','extras','max_offsets','closures','noncommuting','triangle_agreements']
assert C.score({'S':packets[0]['S'],'H':[]})[0]['hits']==dict.fromkeys(C.THRESHOLDS,False)
print(json.dumps({'saved_packets':16,'corrupt_cipher_rejected':True,'zero_ties_and_sign':True,'decision_success_stop_mechanics_doubles_floor':True,'tiny_empty_structure':True,'shared_detector_replay':2}))
# Empty, absent face, active guard and wrong timing fixtures.
from codec220 import run
k={'deck':list(range(5)),'read':[0,1],'fast':[[1,0,2,3,4],[0,1,2,3,4]],'U':[[1,0,2,3,4],list(range(5))]}
assert run([],k,2)==([],0)
try:run([4],k,2,True)
except ValueError:pass
else:raise AssertionError('missing face accepted')
a,g=run([0,0,1,0],k,2); assert g>0 and run(a,k,2,True)[0]==[0,0,1,0]
wrong=copy.deepcopy(k);wrong['fast']=[list(range(5))]*2
assert run([0,0,1,0],wrong,2)[0]!=a
closure=C.closures
try:
 C.closures=lambda *args,**kwargs:(0,'UNKNOWN',1)
 assert C.score(packets[0])[0]['hits']['closures'] is None
finally:C.closures=closure
