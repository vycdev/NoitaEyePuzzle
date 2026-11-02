from law885 import *
from decision885 import *
clock('controls_before');tic=time.monotonic();jobs=keybatch(128,885200000,'control_keys');checks=[];saved=[];witness=None
for m in ['I_ARC','K_N1','K0P']:
 for i in range(128):
  s=source(SETTINGS[4],885210000+i*1000,i);k=key(885200000+i,s['A'],m);p=packet(s,k,m,'CONTROL',i,'controls')
  if witness is None or p['row']['closures']>witness['row']['closures']:witness=p
  if i<16:recount(p)
  if i==0:saved.append((s,p))
 checks.append(dict(machine=m,roundtrips=128,zero_doubles=128,recounts=16))
s,p=saved[0];ss,pp=saved[1];state=dict(selected=['CONTROL'],complete=True,powered=True,reachable=True);faults={}
def runfault(name,source0=None,packet0=None,**kw):
 z=finalize([packet0 or p],[source0 or s],dict(state,**kw));assert z['label']=='FAILED_CONTROL',(name,z);faults[name]=z
x=copy.deepcopy(s);x['generator_inputs'].append('Eye lag');runfault('Eye input',x)
x=copy.deepcopy(s);q=x['placements'][0];x['writes'].append([q['body'],q['start'],0]);runfault('thread object',x)
x=copy.deepcopy(s);x['ancestry_edits'][0]['words'][0]['after']+='x';runfault('unequal replacement',x)
x=copy.deepcopy(s);x['frontier'][0]+=32;runfault('strip before frontier',x)
x=copy.deepcopy(s);x['pt'][0][0]=(x['pt'][0][0]+1)%x['A'];runfault('opening tree',x)
x=copy.deepcopy(s);x['placements'][1]['start']=x['placements'][0]['start'];runfault('same slot TEMPLATE',x)
assert witness['row']['closures']>1
x=copy.deepcopy(witness);x['row']['closures']=1;runfault('capped closures',packet0=x)
x=copy.deepcopy(p);x['row']['source_hash']='wrong';runfault('joint different packets',packet0=x)
runfault('null retains alignment',null_sources=[dict(alignment_changed=0)])
a=[];runfault('half shared reference',half_a=a,half_b=a)
runfault('graded after CANNOT_FIT',selected=[])
fixtures=[]
for want,flags,pr in [
 ('FAILED_CONTROL',dict(fault='fixture'),{}),('INCOMPLETE',dict(complete=False),{}),('UNPOWERED',dict(powered=False),{}),('CANNOT_FIT',dict(selected=[]),{}),('CANNOT_REACH',dict(reachable=False),{}),
 ('THREAD_JOINS',{},dict(CONTROL__I_ARC=dict(map=True,machine=True,joint=True))),('TIES_WITHOUT_MAP',{},dict(CONTROL__I_ARC=dict(map=False,machine=True,joint=False))),
 ('MAP_WITHOUT_LATE',{},dict(CONTROL__I_ARC=dict(map=True,machine=False,joint=False),CONTROL__K_N1=dict(map=True,machine=False,joint=False))),('THREAD_MIXED',{},dict(CONTROL__I_ARC=dict(map=False,machine=False,joint=False)))]:
 st=dict(state,**flags);got=finalize([],[],st,pr);assert got['label']==want,(want,got);fixtures.append(dict(want=want,state=st,parts=pr,result=got))
with(G/'control_packets.jsonl').open('w')as f:
 for s,p in saved:f.write(canon(dict(source=s,packet=p))+'\n')
write(D/'CONTROLS.json',dict(passed=True,checks=checks,faults=faults,branches=fixtures,seconds=time.monotonic()-tic));checkpoint('controls_complete',seconds=time.monotonic()-tic)
