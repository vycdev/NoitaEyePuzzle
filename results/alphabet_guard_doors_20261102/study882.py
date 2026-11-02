from source882 import source,A870,T
from common882 import *
from laws882 import tape,configure,keybatch
from pipeline882 import *
BASES={'controls':882010000,'mainA':882100000,'delay0':882200000,'pilot':882500000,'mainB':882600000}
def run(stage,n,slot=0,slots=1):
 checkpoint(stage+'_before_'+str(slot),n=n);tic=time.monotonic();folder=G/stage/('part'+str(slot));folder.mkdir(parents=True,exist_ok=True)
 if stage=='mainA':assert read(D/'A_PRE_MAIN.json')['passed']
 arms=[c+'_'+t for c in ACELLS for t in TEXTS]if stage!='delay0'else[f'A{F}K1_'+t for F in [0,1]for t in TEXTS]
 null_n=4 if stage=='controls'else 512 if stage=='mainA'else 256
 null_arms=[a for a in arms if 'K1_'in a];counts=collections.Counter();dropped=[];attempted=accepted=0
 with(folder/'packets.jsonl').open('x')as pf,(folder/'rows.jsonl').open('x')as rf:
  while accepted<n//slots:
   batch=[]
   while len(batch)<min(8,n//slots-accepted):
    i=slots*(accepted+len(batch))+slot;t=BASES[stage]+slots*attempted+slot;attempted+=1
    try:ss={text:source(t,i,text)for text in TEXTS}
    except AssertionError as e:
     if 'no24'not in str(e):raise
     dropped.append(dict(trial=t,reason=str(e)));continue
    batch.append((t,i,ss))
   bb=keybatch([dict(trial=t,index=i,A=ss['SB3L']['A'])for t,i,ss in batch],folder/('keys'+str(accepted)))
   for base,(t,i,ss)in zip(bb,batch):
    tapes={(F,r):tape(base,F,r)for F in [0,1]for r in ['K','W']};pairhash={}
    for arm in arms:
     c,text=arm.rsplit('_',1);k=configure(tapes[int(c[1]),c[2]],0 if stage=='delay0'else 3,3*int(c[3]));assert not k.get('not_built'),('NOT_BUILT',arm,k)
     group=c[:3]+text;h=digest([k['S'],k['read'],k['actions'],k['tapes']]);assert group not in pairhash or pairhash[group]==h;pairhash[group]=h
     p=packet(ss[text],k,arm,stage);validate_packet(p,full=stage=='controls');pf.write(canon(p)+'\n');rf.write(canon(row(p))+'\n');counts[arm]+=1
     if accepted<null_n//slots and arm in null_arms:
      q=null(p);validate_packet(q,full=stage=='controls');pf.write(canon(q)+'\n');rf.write(canon(row(q))+'\n');counts[arm+'_NULL']+=1
    accepted+=1
   for f in [pf,rf]:f.flush()
   write(D/(stage.upper()+'_PROGRESS'+str(slot)+'.json'),dict(accepted=accepted,counts=dict(counts),seconds=time.monotonic()-tic,dropped=dropped));print('PROGRESS',stage,slot,accepted,round(time.monotonic()-tic,1),flush=True)
   assert time.monotonic()-tic<(1500 if stage=='mainA'else 1800),'stage time limit';assert elapsed()<12000
 write(D/(stage.upper()+'_RUN'+str(slot)+'.json'),dict(counts=dict(counts),n=n,seconds=time.monotonic()-tic,dropped=dropped));checkpoint(stage+'_complete_'+str(slot),seconds=time.monotonic()-tic,counts=dict(counts))
if __name__=='__main__':run(sys.argv[1],int(sys.argv[2]),int(sys.argv[3])if len(sys.argv)>3 else 0,int(sys.argv[4])if len(sys.argv)>4 else 1)
