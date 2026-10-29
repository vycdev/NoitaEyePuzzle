import json,copy,sys,time
sys.dont_write_bytecode=True
import runner345 as R,measure345 as M,detect345 as D,finalize345 as F
R.clock('control clean rebuild');t=time.monotonic();ids=[345000000];clean=R.export('control_clean',ids,'control');original=R.G/'control_packets.jsonl';scores=R.G/'control_scores.json';result=F.finalize(original,ids,scores,clean)
rows=R.load(original,ids);checks={}
for fault in ('source','action','score'):
 bad=copy.deepcopy(rows);s=json.loads(scores.read_text())
 if fault=='source':bad[0]['pt'][0][30]=(bad[0]['pt'][0][30]+1)%bad[0]['key']['read'].__len__()
 if fault=='action':bad[0]['key']['actions'][0][0],bad[0]['key']['actions'][0][1]=bad[0]['key']['actions'][0][1],bad[0]['key']['actions'][0][0]
 if fault=='score':s[0]['S2']+=1
 p=R.G/('rehashed_'+fault+'.jsonl');p.write_text(''.join(json.dumps(x,separators=(',',':'))+'\n' for x in bad));sp=R.G/('rehashed_'+fault+'_scores.json');R.dump(sp,s)
 try:F.finalize(p,ids,sp,clean);checks[fault]=False
 except (ValueError,AssertionError):checks[fault]=True
assert all(checks.values())
R.dump(R.P/'REBUILD_CONTROL.json',{'comparison':result,'faults':checks,'elapsed_seconds':time.monotonic()-t});R.clock('control rebuild checkpoint')
