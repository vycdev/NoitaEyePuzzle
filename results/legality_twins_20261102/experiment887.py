from common887 import *
from source887 import source,_reads,A870
from sampler887 import build,encrypt,audit,ints
from decoder887 import decode
from fold887 import fold
from battery887 import measure,NAMES,OPEN,O
TEXTS=['SB3L','FSL']
SOURCE_CACHE={}
STAGEID={'invariance':0,'positive':1,'null_W':2,'null_K':3,'pilot':4,'main_train':5,'main_test':6}
def make(stage,setting,text,arm,index):
 # Sources, decks, bank/action tapes and splits all use separate namespaces.
 cell=TEXTS.index(text)*8+['NAT','DOOR','REF'].index(setting)*2+arm
 trial=887000000+STAGEID[stage]*1000000+cell*10000+index
 source_trial=trial
 if stage in ['pilot','main_train','main_test']:
  source_trial=887000000+STAGEID[stage]*1000000+(TEXTS.index(text)*8+arm)*10000+index
  cache_tag=(stage,text,arm,index)
  if cache_tag not in SOURCE_CACHE:SOURCE_CACHE[cache_tag]=source(source_trial,index,text)
  s=SOURCE_CACHE[cache_tag]
 else:s=source(trial,index,text)
 route='K'if arm else'W'
 if stage=='positive':route='W'
 if stage.startswith('null_'):route=stage[-1]
 natural=setting in ['NAT','REF'];A=s['A']if natural else(23 if s['language']=='en'else 22)
 tag=(stage,setting,text,arm,index);k=build(A,route,tag,natural);k['d']=3 if natural else 0;audit(k)
 pt=s['pt']if natural else fold(s['pt'],s['language']);S,guards=encrypt(k,pt)
 recount_guards=[0,0]
 for a,b in zip(pt,S):
  recovered,active,selected=decode(b,k);assert recovered==a,'inverse decoding';recount_guards[0]+=active;recount_guards[1]+=selected
 assert recount_guards==guards,'independent guard census'
 assert (route!='W'or guards==[0,0]);v,r=measure(S,True)
 p=dict(stage=stage,setting=setting,text=text,arm=arm,y=arm,index=index,trial=trial,language=s['language'],book=s['book'],source_hash=s['source_hash'],source_trial=source_trial,plan_hash=s['plan_hash'],key_tag=tag,key_hash=digest(k),route=route,A=A,S=S,guards=guards,features=v,windows=r['windows'],key_validated=True,decoder_characters=1027,bank_action_internal_edges=sum(sum(U[x] in set(k['read']) for x in k['read'])for U in k['actions']))
 p['packet_hash']=digest([stage,setting,text,arm,index,S]);return p,k

def own_null(p):
 dll=A870.T.S.native_source();dll.null759.argtypes=[C.c_void_p]*5+[C.c_uint64]+[C.c_void_p]*3
 mask=[0]*1027;fixed=[0]*1027
 for i,o in enumerate(OFF):
  for t in range(OPEN[i]+1):fixed[o+t]=1
 for i,j,d,s,t in p['windows']:
  for x in range(s,t):mask[OFF[i]+x]=1;mask[OFF[j]+x+d]=1
 out=(C.c_int*1027)();perm=(C.c_int*83)();info=(C.c_int*11)();ns=seed('own-null',p['packet_hash'])
 assert dll.null759(ints(sum(p['S'],[])),ints(mask),ints(fixed),ints(OFF),ints(L),ns,out,perm,info)==0
 S=[list(out[o:o+n])for o,n in zip(OFF,L)]
 for i,(a,b)in enumerate(zip(p['S'],S)):
  assert collections.Counter(a)==collections.Counter(b)
  for t,(x,y)in enumerate(zip(a,b)):
   if fixed[OFF[i]+t]:assert x==y
   if mask[OFF[i]+t]:assert y==perm[x]
 assert all(a!=b for s in S for a,b in zip(s,s[1:]))
 q={k:v for k,v in p.items()if k not in ['S','features','windows','packet_hash','guards','key_hash']};q.update(stage='main_null',control=True,key_validated=False,decoder_characters=0,S=S,features=measure(S),parent_hash=p['packet_hash'],null_seed=ns,null_info=list(info));q['packet_hash']=digest([q['stage'],q['parent_hash'],S]);return q

def run(stage,n,text):
 checkpoint(stage+'_'+text+'_before');tic=time.monotonic();folder=G/stage;folder.mkdir(exist_ok=True)
 with(folder/(text+'.jsonl')).open('x')as f:
  nf=(G/'main_null'/(text+'.jsonl')).open('x')if stage=='main_test'else None
  try:
   for i in range(n):
    SOURCE_CACHE.clear()
    for setting in (['REF','DOOR']if stage=='positive'else ['NAT','DOOR']):
     for arm in [0,1]:
      if stage=='positive'and((setting=='REF'and arm==1)or(setting=='DOOR'and arm==0)):continue
      p,k=make(stage,setting,text,arm,i);f.write(canon(p)+'\n')
      if nf is not None and i<512:nf.write(canon(own_null(p))+'\n')
    if i%128==0:print(stage,text,i,round(time.monotonic()-tic,2),flush=True)
    assert elapsed()<11300,'closeout reserve' 
  finally:
   if nf:nf.close()
 write(D/(stage.upper()+'_'+text+'.json'),dict(n=n,seconds=time.monotonic()-tic,source_reads=sorted(_reads),rows=(2 if stage=='positive'else 4)*n));checkpoint(stage+'_'+text+'_complete',seconds=time.monotonic()-tic)
if __name__=='__main__':run(sys.argv[1],int(sys.argv[2]),sys.argv[3])
