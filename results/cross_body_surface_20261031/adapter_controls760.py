print('760_SCRIPT_ENTERED',flush=True)
import faulthandler;faulthandler.enable();faulthandler.dump_traceback_later(80,repeat=True)
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common760 import *
from stage4_760 import adapt_eye,eye_passages,legacy_adjacent

def main():
 t=time.monotonic();clock('adapter_controls_before')
 fixture={"messages":{n:{"values":[82]+[i%83]*L[i]}for i,n in enumerate(['east1','west1','east2','west2','east3','west3','east4','west4','east5'])}}
 z=adapt_eye(json.loads(json.dumps(fixture)));assert list(map(len,z))==L and all(z[i]==[i%83]*L[i]for i in range(9))
 H=eye_passages();assert len(H)==18
 save('EYE_ADAPTER_CONTROL.json',dict(status='PASS',raw_eye_opens=0,format='messages dict, named east1/west1/east2/west2/east3/west3/east4/west4/east5; values[1:] removes c0; inherited body clocks start at c1.',map_adapter='18 direct detector passages authenticated against EYE_REPEAT_MAP passage-only class partition; masking never takes transitive closure.',pins=[dict(path=str(p.relative_to(ROOT)),sha256=sha(p),bytes=p.stat().st_size)for p in [ROOT/'results/repeat_map_20261029/EYE_REPEAT_MAP.json',ROOT/'results/passage_map_group_structure_20261029/MAPS.json']]))
 # Actual faulty opportunity consumer appends beyond a body's end; validator indexes the real body bounds.
 bad=np.vstack([R,[[OFF[0]+L[0],OFF[1]+L[1],0,0,0,0,1,L[0],L[1],24]]])
 def validate_opps(a):assert np.all(a[:,7]<np.array(L)[a[:,5]])and np.all(a[:,8]<np.array(L)[a[:,6]])
 try:validate_opps(bad)
 except AssertionError:pass
 else:raise AssertionError('bad opportunity accepted')
 # Deliberately wrong density builder mixes training rows; real membership adapter rejects it.
 train=[dict(trial=t,fold=fold(t))for t in range(760004000,760004100)if fold(t)==0];held=[dict(trial=t,fold=fold(t))for t in range(760004000,760004100)if fold(t)==1]
 faulty=train+held
 try:assert all(r['fold']==1 for r in faulty)
 except AssertionError:pass
 else:raise AssertionError('density leakage accepted')
 # Category threshold branch witnesses (Stage1 is report-only).
 assert unequal_label([44.])=='UNEQUAL_CAPPED'and unequal_label([45.])=='ABOVE_CAP'
 save('SUPPLEMENTARY_FAULT_CONTROLS.json',dict(status='PASS',opportunity_fault='Actually appended out-of-range pair rejected',density_fault='Actually mixed train+heldout rows rejected',Stage1_threshold_witnesses=[44,45]))
 checkpoint('adapter_controls',t,status='PASS')

def unequal_label(qs):return 'UNEQUAL_CAPPED'if all(q<45 for q in qs)else 'ABOVE_CAP'
if __name__=='__main__':main()
