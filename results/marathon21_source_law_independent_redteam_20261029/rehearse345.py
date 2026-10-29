import sys,time,json,copy
from pathlib import Path
sys.dont_write_bytecode=True
import runner345 as R,detect345 as D,measure345 as M
R.clock('production throwaway start');t=time.monotonic();ids=[345000000];p=R.export('control',ids,'control');R.clock('production throwaway reload');r=R.process(p,ids,'control');rows=R.load(p,ids)
# Independent run controls: runs end-censored, no-divergence, length 13/17, broken mask.
x=list(range(50));y=x.copy();y[0]=999
hist,spans=D.runs([x,y]);assert spans[0]['length']==49
z=x.copy();z[0]=999;z[14]=998;hist,spans=D.runs([x,z]);assert spans[0]['length']==13
z[14]=x[14];z[18]=998;hist,spans=D.runs([x,z]);assert spans[0]['length']==17
assert D.runs([x,x])==({},[])
# Mutations must fail reload or semantic verification.
checks={}
for mode in ('missing','duplicate','physical','null_histogram','null_protected'):
 a=copy.deepcopy(rows)
 if mode=='missing':a.pop()
 if mode=='duplicate':a[-1]=copy.deepcopy(a[0])
 if mode=='physical':a[0]['S'][0][30]=(a[0]['S'][0][30]+1)%83
 if mode=='null_histogram':a[1]['S'][0][-1]=(a[1]['S'][0][-1]+1)%83
 if mode=='null_protected':a[1]['S'][0][0],a[1]['S'][0][1]=a[1]['S'][0][1],a[1]['S'][0][0]
 q=R.G/('fault_'+mode+'.jsonl');q.write_text(''.join(json.dumps(x)+'\n' for x in a))
 try:R.process(q,ids,'fault_'+mode);checks[mode]=False
 except (ValueError,AssertionError,IndexError,KeyError):checks[mode]=True
assert all(checks.values())
R.dump(R.P/'REHEARSAL.json',{'utc':__import__('datetime').datetime.now(__import__('datetime').timezone.utc).isoformat(),'elapsed_seconds':time.monotonic()-t,'rows':len(rows),'physical_characters':r['physical_chars'],'faults':checks,'run_controls':['no divergence','end-censored','13','17'],'status':'partial: missing physical contrast, score/source/action faults, four-offset carrier and clean regeneration'});R.clock('production throwaway checkpoint')
