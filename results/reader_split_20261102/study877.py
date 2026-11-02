from source877 import source,A870,T
from common877 import *
from laws877 import build,frame,keybatch
from pipeline877 import *
import numpy as np

def anchor(base,t):
 # Actual 787/870 I_ARC action sampler, preserved.
 k=A870.A788.P787.makekey('I_ARC',{'IRREG_R6_3':base['ir']},t);k.update(naming=1,factor='I_ARC',route='anchor');return k

def make_null(p):
 q=null(p);q['parent_key_hash']=digest(p['key']);return q

def run(stage,n,slot=0,slots=1,reports=None):
 checkpoint(stage+'_before_'+str(slot),n=n);tic=time.monotonic();folder=G/stage/('part'+str(slot));folder.mkdir(parents=True,exist_ok=True)
 routes=read(D/'ROUTES.json');arms=PRIMARY+(REPORT if reports is None else reports);null_n=64 if stage=='pilot'else 8 if stage=='controls'else 0
 assert not(folder/'rows.jsonl').exists(),'preserve seeded draws'
 counts=collections.Counter();dropped=[];attempted=0;accepted=0;startbase={'controls':877030000,'pilot':877100000,'main':877200000}[stage]
 with(folder/'packets.jsonl').open('x')as pf,(folder/'rows.jsonl').open('x')as rf,(folder/'sources.jsonl').open('x')as sf:
  while accepted<n//slots:
   assert elapsed()<9900,'global time budget';batch=[]
   while len(batch)<min(8,n//slots-accepted):
    i=slots*attempted+slot;t=startbase+i;attempted+=1
    try:ss={text:source(t,i,text)for text in TEXTS}
    except AssertionError as e:
     if 'no24'not in str(e):raise
     dropped.append(dict(trial=t,reason=str(e)));continue
    batch.append((t,i,ss))
   bases=keybatch([dict(trial=t,index=i,A=ss['FSL']['A'])for t,i,ss in batch],folder/('keys'+str(accepted)))
   for base,(t,i,ss)in zip(bases,batch):
    keys={c:build(frame(base,c,t),base['seed'],c,'G'if routes[c]=='G'else'W')for c in CELLS}
    k111=keys['111'];keys['I_ARC']=anchor(base,t)
    for a in arms:
     c,text=a.rsplit('_',1);k=copy.deepcopy(keys['111'if c in ['11C','111D2','111D1']else c])
     if c=='11C':k['naming']=2
     if c=='111D2':k['d']=2
     if c=='111D1':k['d']=1
     assert not k.get('not_built'),('NOT_BUILT',a,k)
     p=packet(ss[text],k,a,stage);validate_packet(p,full=stage=='controls');pf.write(canon(p)+'\n');rf.write(canon(row(p))+'\n');counts[a]+=1
     if accepted<null_n//slots:
      q=make_null(p);validate_packet(q,full=stage=='controls');pf.write(canon(q)+'\n');rf.write(canon(row(q))+'\n');counts[a+'_NULL']+=1
    for s in ss.values():sf.write(canon(s)+'\n')
    accepted+=1
   for f in [pf,rf,sf]:f.flush()
   write(D/(stage.upper()+'_PROGRESS'+str(slot)+'.json'),dict(accepted=accepted,counts=dict(counts),seconds=time.monotonic()-tic,dropped=dropped))
   print('PROGRESS',stage,slot,accepted,round(time.monotonic()-tic,1),flush=True)
   limit=1500 if stage=='controls'else 1800 if stage=='pilot'else 2700
   assert time.monotonic()-tic<limit,'stage time budget'
 write(D/(stage.upper()+'_RUN'+str(slot)+'.json'),dict(counts=dict(counts),n=n,slots=slots,seconds=time.monotonic()-tic,dropped=dropped))
 checkpoint(stage+'_complete_'+str(slot),seconds=time.monotonic()-tic,counts=dict(counts))

def selected_nulls(slot,slots=2):
 alloc=read(D/'ALLOCATION.json');arms=alloc['null_arms'];nn=alloc['null_n'];checkpoint('nulls_before_'+str(slot),arms=arms);tic=time.monotonic();folder=G/'main'/('part'+str(slot));counts=collections.Counter()
 with(folder/'null_packets.jsonl').open('x')as pf,(folder/'null_rows.jsonl').open('x')as rf:
  for p in lines(folder/'packets.jsonl'):
   if p['id']not in arms or counts[p['id']]>=nn//slots:continue
   q=make_null(p);validate_packet(q);pf.write(canon(q)+'\n');rf.write(canon(row(q))+'\n');counts[p['id']]+=1
 write(D/('NULL_RUN'+str(slot)+'.json'),dict(counts=dict(counts),seconds=time.monotonic()-tic));checkpoint('nulls_complete_'+str(slot),seconds=time.monotonic()-tic)
if __name__=='__main__':
 if sys.argv[1]=='nulls':selected_nulls(int(sys.argv[2]))
 else:run(sys.argv[1],int(sys.argv[2]),int(sys.argv[3])if len(sys.argv)>3 else 0,int(sys.argv[4])if len(sys.argv)>4 else 1,read(D/'ALLOCATION.json')['reports']if sys.argv[1]=='main'else None)
