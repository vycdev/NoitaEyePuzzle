"""Two-worker ceiling is enforced by the serial controller; each worker is single-threaded."""
from runtime900 import *
from features900 import measure
MACHINES=['I_ARC','K_N1','W_N1','K0P','AK03_A22','AW03_A22','B2','CL1']
def trial(stage,text,i,m):return 900100000+{'controls':0,'pilot':1,'main':2}[stage]*10000000+['SB3L','FSL'].index(text)*1000000+i*100+MACHINES.index(m)
def packet(s,m,stage,text,i,tag=None):
 t=trial(stage,text,i,m)+(500000 if tag else 0);actual='I_ARC'if m.startswith('I_ARC_')else m
 k=key(t,22 if m.endswith('A22')else s['A'],actual);pt=machine_text(s,m);S,guards=cipher(pt,k,audit=True);v=measure(S)
 pid=f'{stage}:{text}:{tag or "graded"}:{m}:{i}'
 r=dict(packet_id=pid,stage=stage,text=text,machine=m,split='train'if i<256 else'test',index=i,trial=t,language=s['language'],book=s['book'],source_hash=s['source_hash'],plan_hash=s['plan_hash'],S=S,features=v,feature_source='ciphertext_only',cipher_hash=digest(S),key_hash=digest(k),guards=guards,decoded_characters=1027)
 return r,k,pt
def run(stage,text):
 setup();checkpoint(stage+'_'+text+'_before');folder=G/stage;folder.mkdir(exist_ok=True);tic=time.monotonic()
 if stage=='pilot':
  jobs=[dict(trial=trial(stage,text,i,m),A=27 if i%2==0 else 30)for i in range(512)for m in ('K_N1','W_N1')]
  bases(jobs,stage+'_'+text+'_keys')
 n=512 if stage!='main'else 1024
 with(folder/(text+'.jsonl')).open('x')as f,(folder/(text+'_audit.jsonl')).open('x')as af:
  for i in range(n):
   if stage=='controls':
    for arm,m in enumerate(('I_ARC','CL1')):
     s=source(text,seed('source',stage,text,'positive',arm,i),i);r,k,pt=packet(s,m,stage,text,i);r['contrast']='POSITIVE';f.write(canon(r)+'\n')
     if i<16:af.write(canon(dict(row=r,key=k,pt=pt))+'\n')
    s=source(text,seed('source',stage,text,'null',i),i)
    for arm in (0,1):
     m='I_ARC';t=trial(stage,text,i,m)+500000+arm*200000
     k=key(t,s['A'],m);S,g=cipher(s['pt'],k,True);r=dict(packet_id=f'{stage}:{text}:null:{arm}:{i}',stage=stage,text=text,machine='I_ARC_'+str(arm),split='train'if i<256 else'test',index=i,trial=t,language=s['language'],book=s['book'],source_hash=s['source_hash'],plan_hash=s['plan_hash'],S=S,features=measure(S),feature_source='ciphertext_only',cipher_hash=digest(S),key_hash=digest(k),guards=g,decoded_characters=1027,contrast='NULL')
     f.write(canon(r)+'\n')
     if i<16:af.write(canon(dict(row=r,key=k,pt=s['pt']))+'\n')
   elif stage=='pilot':
    ss={arm:source(text,seed('source',stage,text,arm,i),i)for arm in (0,1)}
    for m in MACHINES[:-1]:
     arm=0 if m in ('I_ARC','W_N1','AW03_A22')else 1;r,k,pt=packet(ss[arm],m,stage,text,i);f.write(canon(r)+'\n')
     if i<16 or 256<=i<272:af.write(canon(dict(row=r,key=k,pt=pt))+'\n')
   if i%64==63:checkpoint(stage+'_'+text+'_progress',completed=i+1,seconds=time.monotonic()-tic)
   assert(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()<12500,'science closeout reserve'
 write(D/(stage.upper()+'_'+text+'_GEN.json'),dict(seconds=time.monotonic()-tic,n_index=n,plan_pins=PLAN_PINS,decoded_all_packets=True))
 checkpoint(stage+'_'+text+'_complete',seconds=time.monotonic()-tic)
if __name__=='__main__':run(sys.argv[1],sys.argv[2])
