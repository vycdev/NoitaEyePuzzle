from common881 import *
import copy
from rebuild881 import frame,encode
from checkA881 import fast_actions,oldcodec,normalize
from conditional881 import Conditional
from inverse881 import decode
from observer881 import measure
from reuse881 import source,source_plan,RECOUNT
from decision881 import *
QS={}
def key(trial,A,which='K0P',reader='FIXED',fault=None):
 ir=reader=='IRREG'
 if which=='K0Q'and not ir:
  if A not in QS:QS[A]=Conditional(A)
  k=QS[A].draw(random.Random(seed('A-Q',trial,A)))
 else:k=frame(A,random.Random(seed('A-frame',trial,A,reader)),ir)
 return fast_actions(k,trial,ir,fault)

def packet(s,k,cell,index,stage):
 S=[];guards=0
 for p in s['pt']:
  c,g=encode(p,k);S.append(c);guards+=g;assert decode(c,k)==p,'SEPARATE_DECODE'
 r,H=measure(S);r.update(cell=cell,index=index,stage=stage,trial=s['trial'],language=s['language'],book=s['book'],guards=guards,packet_hash=digest(S),source_hash=digest(s['pt']))
 return dict(S=S,H=H,row=r,key=k,pt=s['pt'])
def run(stage,n,resume=False):
 clock('A_'+stage+'_before');tic=time.monotonic();folder=G/('A_'+stage);folder.mkdir(exist_ok=True);rows=[]
 begin=0;mode='w'
 if resume:
  rows=[json.loads(line)for line in(folder/'rows.jsonl').open()];begin=max(r['index']for r in rows)+1;mode='a'
  started=next(datetime.datetime.fromisoformat(json.loads(line)['utc']).timestamp()for line in(D/'CLOCK.jsonl').read_text().splitlines()if json.loads(line)['stage']=='A_main_before');tic=time.monotonic()-(time.time()-started)
 base={'pilot':881520000,'main':881620000,'fault_power':881530000,'fault_power2':881540000,'fault_power3':881570000}[stage];cells=list(A_OLD)if not stage.startswith('fault_power')else(['K0P_D3_IRREG_FSL','K0P_D3_IRREG_SB3L']if stage=='fault_power3'else['K0P_D0_FIXED_FSL'])
 if stage=='main':assert read(D/'A_CONTROLS.json')['passed']and read(D/'A_POWER.json')['pass']
 with(folder/'rows.jsonl').open(mode)as rf,(folder/'packets.jsonl').open(mode)as pf:
  for i in range(begin,n):
   assert time.monotonic()-tic<1500 if stage=='main'else time.monotonic()-tic<1200
   t=base+i;ss={x:source(x,t,i)for x in set(c.split('_')[-1]for c in cells)};A=ss[next(iter(ss))]['A'];keys={}
   for c in cells:
    model,delay,reader,text=c.split('_');tag=model,reader
    if tag not in keys:keys[tag]=key(t,A,model,reader,('composition'if stage=='fault_power3'else'legality')if stage.startswith('fault_power')else None)
    k=dict(keys[tag],d=int(delay[1:]));p=packet(ss[text],k,c,i,stage);r=p['row'];rows.append(r);rf.write(canon(r)+'\n');pf.write(canon(p)+'\n')
   if i%32==31:rf.flush();pf.flush();clock('A_'+stage+'_progress',index=i+1,seconds=time.monotonic()-tic)
 tables=finalA(rows,dict(complete=True,powered=True));tables['seconds']=time.monotonic()-tic;write(D/('A_'+stage.upper()+'.json'),tables);checkpoint('A_'+stage+'_complete',n=n,seconds=tables['seconds'],label=tables['label']);return rows
if __name__=='__main__':run(sys.argv[1],int(sys.argv[2]))
