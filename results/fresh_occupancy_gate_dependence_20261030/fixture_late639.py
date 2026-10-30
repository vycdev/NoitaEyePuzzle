import json,subprocess
import run639 as R
from extra639 import discover
R.M.clock('late_fixture_before')
a=[0,1,2,3,4,5,6,7,8,9,10,11];b=[0,20,2,3,24,5,6,27,28,29,30,31]
x=[a,b]+[[i]+[40+i,50+i]*5 for i in range(2,9)];y=[v[:] for v in x];y[1][2]=22;y[1][5]=25;y[1][6]=26
p=R.G/'late_fixture_inputs.json';o=R.G/'late_fixture_discovered.json';p.write_text(json.dumps([x,y]));subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(R.D/'discover639.cjs'),str(p),str(o)],check=True,env=R.os.environ,cwd=R.ROOT)
packets=json.loads(o.read_text());rows=[]
for i,q in enumerate(packets):
 assert discover(q['S'])==q['H'];q.update(id=['K0','LF4_TC6'][i],trial=1,language='en',book={'id':1});rows.append(R.score(q))
assert rows[0]['lag_counts'][:8]==[1,1,0,1,1,0,0,0] and rows[1]['lag_counts'][:8]==[0,1,0,0,0,0,0,0]
assert rows[0]['opportunities'][:8]==[1]*8 and rows[1]['opportunities'][:8]==[1]*8
R.write_report(rows,R.G/'fixture_late_writer');R.save('LATE_FIXTURE.json',dict(status='PASS',early_late_hits=[[1,1,0,1,1,0,0,0],[0,1,0,0,0,0,0,0]],opportunities=[1]*8,chronology='supplemented after main; does not repair pre-pilot completeness'));R.M.clock('late_fixture_checkpoint')
