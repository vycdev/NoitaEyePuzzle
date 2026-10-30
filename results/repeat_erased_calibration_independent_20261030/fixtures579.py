import json,copy,subprocess,sys
from study579 import *
clock('controls_before')
assert subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'controls579.cjs')],check=True,capture_output=True).returncode==0
p=[[i*1000+t for t in range(120)] for i in range(9)]
m,_=truth(p);assert counts(m)==[0,0]
p[0][30:38]=[777]*8;m,_=truth(p);assert m[0]==set(range(30,38)) and counts(m)==[8,8]
p=[[i*1000+t for t in range(120)] for i in range(9)];p[1][:4]=p[0][:4];m,_=truth(p);assert counts(m)==[8,0]
p[1][24:28]=p[0][24:28];m,_=truth(p);assert counts(m)==[16,6]
p=[[i*1000+t for t in range(120)] for i in range(9)];p[1][30:54]=p[0][30:54]
h=[dict(i=0,j=1,start=29,other_start=29,length=26,strength=4),dict(i=0,j=1,start=30,other_start=30,length=24,strength=5)]
r,f,e=raw(p,h);assert r==[52,52] and f==2 and e==[4,4];m,_=truth(p);assert counts(m)==[48,48]
h=[dict(i=0,j=1,start=30,other_start=30,length=24,strength=4)];assert raw(p,h)[0]==[0,0]
h=[dict(i=0,j=1,start=0,other_start=0,length=97,strength=1)];assert raw(p,h)[0]==[194,144]
assert all(n*k!=97 for n in range(24,1028) for k in range(3,n+1))
packet=run('control_positive',[dict(trial=579910000,level=5)])[0];positive=row(packet);assert len(packet['events'])==2 and packet['events'][0]['length']>=24 and positive['planted']==[52,52] and positive['raw'][0]>0
negative=load('development')[0];assert row(negative)['planted']==[0,0]
# Serialized output is replayed by an independent deck-oriented implementation;
# deliberate key fault must be rejected.
subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'replay579.cjs'),str(G/'control_positive/packets.jsonl')],check=True)
fault=copy.deepcopy(packet);fault['key']['deck'][0],fault['key']['deck'][1]=fault['key']['deck'][1],fault['key']['deck'][0]
(G/'control_positive/fault.jsonl').write_text(json.dumps(fault)+'\n')
assert subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'replay579.cjs'),str(G/'control_positive/fault.jsonl'),str(END-1200)],capture_output=True).returncode!=0
# Exercise serialized rows through both verdicts and an empty reconstruction.
dev=[row(x) for x in load('development')];fixture=[]
for level in L:
 for i in range(8):
  r=copy.deepcopy(dev[i]);r['level']=level;r['raw']=[0,0];r['total']=[0,0]
  if level in (10,20):r['raw']=[5,5];r['total']=[5,5]
  fixture.append(r)
assert summarize(fixture,[0,0])['verdict']=='PASS';fixture[8]['raw']=[1,1];assert summarize(fixture,[0,0])['verdict']=='ESTIMATOR_INVALID';fixture[8]['raw']=[0,0]
for r in fixture:
 if r['level'] in (10,20):r['raw']=[0,0]
assert summarize(fixture,[0,0])['verdict']=='UNPOWERED'
g=G/'rehearsal_rebuild';g.mkdir(exist_ok=False);dump(g/'rows.json',fixture);dump(g/'report.json',summarize(fixture,[0,0]));assert summarize(json.loads((g/'rows.json').read_text()),[0,0])==json.loads((g/'report.json').read_text())
devinfo=json.loads((P/'DEVELOPMENT.json').read_text());assert devinfo['sensitivity'] and devinfo['runtime_pass']
dump(P/'CONTROLS.json',{'status':'PASS','short_array_oracles':60,'fixtures':['overlap','nested','same-body overlap','protected','cross-boundary','zero','false flanks','both domains','96/97 comparator','isolated 52-endpoint copy','zero plant','physical key fault','serialized verdict and empty rebuild'],'development_sensitivity':True,'runtime_forecast_seconds':devinfo['doubled_forecast_including_rebuild']})
clock('controls_checkpoint')
