from rc1140_redteam import *
def mask(model,cap=10):
 kind,mid,K,acts,sz,ctx=spec('1137',model);lib=__import__('rc1140_engine').LIB;fn=lib.rc_mask;fn.argtypes=[C.c_int]*3+[C.c_void_p]*2+[C.c_double,C.c_void_p];out=arr([0]*98);rc=fn(mid,83,27,sz,ctx,cap,out)
 if rc!=1:return dict(status='UNKNOWN_POSITIVE_SEARCH_CAP' if rc<0 else 'UNKNOWN_FIXED_PREFIX_EMPTY')
 pt=[list(out[:49]),list(out[49:])];ct=NEW['encode'](model,[0,1,0],pt);assert [a==b for a,b in zip(*ct)]==MASK;return dict(status='FEASIBLE',plaintext=pt,ciphertext=ct,key=[0,1,0])
def census_context(model,ct,cap=30):
 kind,mid,K,acts,sz,ctx=spec('1137',model);B=len(ct);n=83;total=sum(map(len,ct));charts=arr([x for k in range(4) for b in range(B) for x in NEW['chart'](b,k)]);lib=__import__('rc1140_engine').LIB;fn=lib.rc_packet;fn.argtypes=[C.c_int]*3+[C.c_void_p]*3+[C.c_int,C.c_void_p,C.c_double]+[C.c_void_p]*3;out=arr([0]*(3*27224));text=(C.c_int*(27224*total))();info=arr([0,0]);rc=fn(mid,n,27,ctx,charts,arr(list(map(len,ct))),B,arr(sum(ct,[])),cap,out,text,info);solutions=[]
 for i in range(info[1]):
  key=list(out[3*i:3*i+3]);flat=list(text[i*total:(i+1)*total]);pt=[];at=0
  for row in ct:pt.append(flat[at:at+len(row)]);at+=len(row)
  assert NEW['encode'](model,key,pt)==ct;ns=dict(NEW);defs(M95/'scripts/m95_1137_literal.py',{'literal'},ns);assert ns['literal'](model,key,pt)==ct;solutions.append(dict(key=key,plaintext=pt))
 return dict(status='COMPLETE' if rc==0 else 'CAPPED',tested=info[0],solutions=solutions)
def context_word(model,key,obs):
 k,u,v=key
 def dfsword(t,s,word):
  if t==len(obs):return word
  for a in range(27):
   z,raw=NEW['emit'](model,k,s,a,t,0,83,27,u,v,99);g=(u*z+v)%83
   if obs[t]>=0 and obs[t]!=g:continue
   ns=NEW['advance'](model,k,s,a,z,raw,g,t,0,83,27,99);r=dfsword(t+1,ns,word+[a])
   if r is not None:return r
  return None
 word=dfsword(0,NEW['initial'](),[]);assert word is not None;ns=dict(NEW);defs(M95/'scripts/m95_1137_literal.py',{'literal'},ns);ct=ns['literal'](model,key,[word])[0];assert all(g<0 or ct[t]==g for t,g in enumerate(obs));return word

def minimal_context(model,row):
 # Complete forward DFS decides every key and every omitted source.
 hi=None
 for H in range(7,25):
  res=partial('1137',model,row[:H],cap=30)
  if res['status']!='COMPLETE':return dict(status='UNKNOWN_PREFIX_CAP')
  if not res['keys']:hi=H;break
 if hi is None:return dict(status='UNKNOWN_NO_PREFIX24')
 keep=list(range(hi))
 for t in list(keep):
  obs=[g if j in keep and j!=t else -1 for j,g in enumerate(row[:hi])];res=partial('1137',model,obs,cap=30)
  if res['status']!='COMPLETE':return dict(status='UNKNOWN_DELETION_CAP')
  if not res['keys']:keep.remove(t)
 obs=[g if j in keep else -1 for j,g in enumerate(row[:hi])];res=partial('1137',model,obs,cap=30);assert res['status']=='COMPLETE' and not res['keys'];witnesses=[]
 for t in keep:
  trial=list(obs);trial[t]=-1;res=partial('1137',model,trial,cap=30);assert res['status']=='COMPLETE' and res['keys'];key=res['keys'][0];word=context_word(model,key,trial);witnesses.append(dict(deleted=t,key=key,word=word))
 return dict(status='UNSAT',deletion_minimal=True,first_death=hi,cells=[dict(body=0,clock=j,glyph=row[j]) for j in keep],partial=obs,deletion_witnesses=witnesses)
