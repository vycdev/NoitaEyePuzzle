from law885 import *
from decision885 import finalize
import rebuild881 as B
from inverse881 import decode as slow_decode
worker=int(sys.argv[1]);clock('K0_correct_before',worker=worker);tic=time.monotonic();oldtime=read(D/'STAGE_BUDGET.json')['conservative_all_mains_seconds'];base=886400000;sel=read(D/'SELECTION.json')['selected'];folder=G/'k0_corrected';folder.mkdir(exist_ok=True);lib=C.CDLL(str(G/'encoder881.dylib'));lib.sample881.argtypes=[C.c_void_p,C.c_void_p,C.c_int,C.c_void_p,C.c_int,C.c_void_p,C.c_int,C.c_uint32,C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_void_p]
def old_key(trial,A):
 k=B.frame(A,random.Random(seed('A-frame',trial,A,'FIXED')),False);wf,wn=B.supports(k['S'],k['read'],set(k['F']));aa=(C.c_int*(83*A))();tt=(C.c_int*(16*A))();at=(C.c_int*A)();rc=lib.sample881(K.ints(k['S']),K.ints(k['read']),A,K.ints(wf),len(wf),K.ints(wn),len(wn),B.Stream(trial).s,0,0,aa,tt,at);assert rc==0
 k.update(actions=[list(aa[83*a:83*(a+1)])for a in range(A)],kind='K0',irreg=False,d=0,window=0,form=0,guard=True,spare=next(p for p in range(83)if p not in k['read']),attempts=list(at),WF=wf,WN=wn)
 return k

def inverse_decode(cipher,k,inverses):
 # Independent location update, inverse maps precomputed once per key. No call
 # to encoder, naming code or its gather operation.
 locations=[0]*83
 for at,c in enumerate(k['deck']):locations[c]=at
 names={p:a for a,p in enumerate(k['read'])};last=None;plain=[]
 for c in cipher:
  physical=locations[c]
  if last is not None and locations[last]in names and physical==k['spare']:physical=locations[last]
  a=names[physical];plain.append(a);locations=[inverses[a][p]for p in locations];last=c
 return plain
rows=[];records=[];audit=collections.Counter();keys=0
with(folder/f'rows{worker}.jsonl').open('w')as rf,(folder/f'packets{worker}.jsonl').open('w')as pf:
 for i in range(worker,512,2):
  assert oldtime+time.monotonic()-tic<3600,'all mains60m cap'
  t=base+i;A=27 if i%2==0 else 30;k=old_key(t,A);keys+=1;inverses=[]
  for U in k['actions']:
   iv=[0]*83
   for p,q in enumerate(U):iv[q]=p
   inverses.append(iv)
  for j,law in enumerate(sel):
   s=source(next(x for x in SETTINGS if x['id']==law),t*1000+j*10000000,i);S=[]
   for body in s['pt']:
    c,ng,ns=K.encode(k,body);assert inverse_decode(c,k,inverses)==body
    if i<16:assert slow_decode(c,k)==body
    assert all(x!=y for x,y in zip(c,c[1:]));S.append(c)
   r,H=observe(S);mr=maprow(s);r.update(index=i,trial=s['trial'],stage='K0_corrected',cell=law+'__K0P',law=law,machine='K0P',language=s['language'],book=s['book'],source_hash=digest(s['pt']),packet_hash=digest(S),MAPW=mr['MAPW'],joint_map_late=bool(mr['MAPW']and r['LATE5']),joint_map_cmm5=bool(mr['MAPW']and r['CMm5']),diagnostic=True,efficacy_credit=False,constructor='881 fixed-reader regional frame and K0P named-letter acceptance; no independent-bank conditioning')
   p=dict(S=S,H=H,row=r,key=k,pt=s['pt']);rows.append(r);rf.write(canon(r)+'\n');pf.write(canon(p)+'\n')
   if i<16 or r['CMm5']or r['joint_map_late']or r['joint_map_cmm5']:records.append(p);audit[r['cell']]+=1
  if keys%32==0:rf.flush();pf.flush();clock('K0_correct_progress',worker=worker,keys=keys,seconds=time.monotonic()-tic)
zz=finalize(records,[],dict(selected=sel,fault='NULL_CHANGED_REPEAT_MAP'));assert zz['error']is None and zz['label']=='FAILED_CONTROL'
write(D/f'K0_CORRECT_WORKER{worker}.json',dict(keys=keys,rows=len(rows),seconds=time.monotonic()-tic,audits=dict(audit),decoder_checks=True,zero_doubles=True,label='FAILED_CONTROL'));checkpoint('K0_correct_complete_'+str(worker),worker=worker,seconds=time.monotonic()-tic)
