"""Additional existing literal implementations; same carrier and key rules."""
import sys,ast,json,hashlib,random,time,heapq
from pathlib import Path
from collections import Counter
import dictionary_key_sweep as main
from dictionary_cipher_core import njit,np,derive,find,alphakey,ordchar,utf8,sha256,shuffle_power,powinv,xgak_action
ROOT=main.ROOT;OUT=main.OUT;GEN=main.GEN
# Historical complete82 inventory, now a carrier: only declared small text counts valid.
P82=''.join(sorted(set(' '+ 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789ÅÄÖåäö'+ '.,:;!?\'-"()/=')))
assert len(P82)==82
P82C=np.array([ord(c) for c in P82],np.int64)
BASE30='ABCDEFGHIJKLMNOPQRSTUVWXYZ ÅÄÖ'
EXTRAS=['shared_swap30','shared_swap82','pure_prefix_flip','rc4_hold','rank_mask_insertion','hutton1','hutton2','signed_cyclic','isotope','columnar_steps','reserved_chaocipher','compact_ring','plaintext_autokey','multiplicative_autokey','swap_or_not','sparse_faro']
SOURCES={
 'shared_swap30':'tier1_keyword_shared_swap_deck.py','shared_swap82':'tier1_shared_swap_complete82.py','pure_prefix_flip':'tier1_prefix_flip_hold_deck.py','rc4_hold':'tier1_rc4_hold_deck.py','rank_mask_insertion':'tier1_keyword_rank_deck.py','hutton1':'tier1_hutton_gap.py','hutton2':'tier1_hutton2_gap.py','signed_cyclic':'tier1_signed_keyword_autokey.py','isotope':'tier1_keyword_isotope_autokey.py','columnar_steps':'tier1_keyword_columnar_steps.py','reserved_chaocipher':'tier1_small_chaocipher.py','compact_ring':'tier1_compact_ring_chaocipher.py','plaintext_autokey':'tier1_plaintext_feedback_autokey.py','multiplicative_autokey':'tier1_multiplicative_plaintext_autokey.py','swap_or_not':'tier1_swap_or_not_literal.py','sparse_faro':'tier1_sparse_faro_literal.py'}

def defs(filename,names,env=None):
 raw=(ROOT/'scripts'/filename).read_bytes();tree=ast.parse(raw.decode('utf-8-sig'));nodes=[x for x in tree.body if isinstance(x,(ast.FunctionDef,ast.ClassDef)) and x.name in names];assert set(x.name for x in nodes)==set(names)
 ns=dict(hashlib=hashlib,unicodedata=main.unicodedata);ns.update(env or {});exec(compile(ast.Module(body=nodes,type_ignores=[]),filename+'[pure]', 'exec'),ns);return ns

@njit(cache=True)
def inventory(key,kind):
 base=np.array(list(range(65,91))+[32,197,196,214],np.int64) if kind==0 else P82C
 out=np.empty(len(base),np.int64);n=0
 for c in key:
  if find(base,c)>=0 and find(out[:n],c)<0:out[n]=c;n+=1
 for c in base:
  if find(out[:n],c)<0:out[n]=c;n+=1
 return out

@njit(cache=True)
def extinit(key,op,m,length,variant):
 D=derive(key,0);inv=np.empty(83,np.int64)
 for j in range(83):inv[D[j]]=j
 base=np.array(list(range(65,91))+([32] if m==27 else [32,197,196,214]),np.int64)
 P=inventory(key,0 if op in (0,7,9,13) else 1)
 if op in (8,):
  # Exact ordinary order in baseline; mixed order sensitivity is existing variant1.
  P=base.copy() if variant==0 else inventory(key,0)
 if op==14:P=base.copy()
 if op in (10,11):
  # The old small Chaocipher rejects unsupported key characters; compact ring filters.
  P=base.copy()
  if op==10:
   for c in key:
    if find(base,c)<0:return D,inv,P,np.zeros((1,83),np.int64),np.zeros(1,np.int64),False
  else:
   P=np.empty(m,np.int64);count=0
   for c in key:
    if find(base,c)>=0 and find(P[:count],c)<0:P[count]=c;count+=1
   for c in base:
    if find(P[:count],c)<0:P[count]=c;count+=1
 bank=np.zeros((3,83),np.int64);masks=np.zeros(len(key),np.int64)
 if op==3:
  bs=utf8(key);j=0;D=np.arange(83,dtype=np.int64)
  for i in range(83):j=(j+D[i]+bs[i%len(bs)])%83;D[i],D[j]=D[j],D[i]
 if op in (0,1):bank[0]=np.concatenate((np.array([0],np.int64),xgak_action(key,0,False)))
 if op==4:
  for j in range(len(key)):masks[j]=find(P,key[j]) if find(P,key[j])>=0 else key[j]%82
 if op in (5,6):
  for j in range(len(key)):
   masks[j]=find(P82C,key[j])+1
   if masks[j]<=0:return D,inv,P,bank,masks,False
 if op==7:bank[0,:30]=np.array(list(range(1,16))+list(range(68,83)),np.int64)
 if op==8:
  other=derive(key,1);rho=np.empty(83,np.int64)
  for j in range(83):rho[other[j]]=j
  forbidden=np.zeros(83,np.int64)
  for c in range(83):forbidden[(inv[c]-rho[c])%83]=1
  offsets=np.array([q for q in range(83) if not forbidden[q]],np.int64)
  if len(offsets)<m:return D,inv,P,bank,masks,False
  bank[0,:m]=offsets[:m];bank[1]=rho
 if op==9:bank[0,:30]=xgak_action(key,0,False)[:30]
 if op==10:
  right=np.arange(83,dtype=np.int64);n=0
  for c in key:
   j=find(base,c)
   if find(right[:n],j)<0:right[n]=j;n+=1
  for j in range(83):
   if find(right[:n],j)<0:right[n]=j;n+=1
  bank[0]=right
 if op==12:
  P=P82C.copy()
  for j in range(len(key)):
   masks[j]=find(P,key[j])
   if masks[j]<0:return D,inv,P,bank,masks,False
 if op==15:bank[0]=shuffle_power(0,1)
 return D,inv,P,bank,masks,True

@njit(cache=True)
def extcrypt(data,previous,key,op,m,variant=0,decrypt=True,stop=True,prepared=None):
 # Every mutable state resets to the prepared literal state per original message.
 init=extinit(key,op,m,len(data),variant) if prepared is None else prepared
 D,inv,P,bank,masks,support=init;out=np.full(len(data),-1,np.int64)
 if not support:return out,False
 D=D.copy();R=bank[0].copy();prev=inv[previous];prevlabel=previous;jj=0;a=1+sum(key)%82
 numeric=np.full(len(data),-1,np.int64)
 for t in range(len(data)):
  value=data[t];token=-1;char=-1;rank=0
  if op in (5,6,12):
   if decrypt:
    delta=((inv[value]-inv[prevlabel]) if op==12 else (value-prevlabel))%83;prevlabel=value
    if delta==0:break
    if op in (5,6):
     y=find(P,P82C[delta-1]);shift=masks[t%len(key)]+(find(P82C,P[0])+1 if op==6 else 0);x=(y-shift)%82;char=P[x];P=P.copy();P[x],P[y]=P[y],P[x]
    else:
     k=masks[t] if t<len(key) else numeric[t-len(key)]
     if k<0:break
     p=(delta-1-k)%82;numeric[t]=p;char=P[p]
   else:
    char=value
    if op in (5,6):
     x=find(P,char);shift=masks[t%len(key)]+(find(P82C,P[0])+1 if op==6 else 0);y=(x+shift)%82;p=find(P82C,P[y]);P=P.copy();P[x],P[y]=P[y],P[x]
    else:
     p=find(P,char);numeric[t]=p;k=masks[t] if t<len(key) else numeric[t-len(key)];p=(p+k)%82
    prevlabel=D[(inv[prevlabel]+1+p)%83] if op==12 else (prevlabel+1+p)%83;out[t]=prevlabel;continue
  elif op in (7,8,9,13):
   if decrypt:
    now=inv[value]
    if op==7:r=(now-prev)%83;token=find(bank[0,:30],r)
    elif op==8:r=(now-bank[1,prevlabel])%83;token=find(bank[0,:m],r)
    elif op==9:r=(now-prev)%83;token=find(bank[0,:30],r)
    else:
     r=(now-prev)*powinv(a)%83;token=find(np.array(list(range(1,16))+list(range(68,83)),np.int64),r)
     if token>=0:
      z=token+1 if token<15 else token-30
      factor=1
      for _ in range(abs(z)):factor=factor*(2 if z>0 else 42)%83
      a=a*factor%83
    prev=now;prevlabel=value
    if token>=0:char=P[token]
   else:
    token=find(P,value)
    r=bank[0,token] if op in (7,8,9) else token+1 if token<15 else token-30
    now=(bank[1,prevlabel]+r)%83 if op==8 else (prev+(a*r if op==13 else r))%83
    if op==13:
     factor=1
     for _ in range(abs(r)):factor=factor*(2 if r>0 else 42)%83
     a=a*factor%83
    out[t]=D[now];prev=now;prevlabel=out[t];continue
  elif op in (10,11):
   if op==10:
    at=find(R,82);R[0],R[at]=R[at],R[0]
    if decrypt:rank=find(D,value);p=R[rank];char=P[p] if p<len(P) else -1
    else:rank=find(R,find(P,value));out[t]=D[rank]
   else:
    # Compact ring marker is -1, canonical at0 after each update.
    if t==0:R=np.concatenate((np.array([-1],np.int64),P))
    if decrypt:rank=find(D,value);char=R[rank] if 1<=rank<len(R) else -1
    else:rank=find(R,value);out[t]=D[rank]
    if char<0 and decrypt:break
   D=np.roll(D,-rank);v=D[1]
   for j in range(1,41):D[j]=D[j+1]
   D[41]=v
   R=np.roll(R,-(rank+1));mid=41 if op==10 else len(R)//2;v=R[2]
   for j in range(2,mid):R[j]=R[j+1]
   R[mid]=v
   if op==11:R=np.roll(R,-find(R,-1))
   if not decrypt:continue
  else:
   if op==3:
    bs=utf8(key);i=1+t%82;jj=(jj+i+bs[t%len(bs)])%82;k=1+jj;D[i],D[k]=D[k],D[i]
   if decrypt:
    rank=find(D,value)
    if op==4:
     p=(rank-1-masks[t%len(key)]-variant*t)%82 if rank else -1;char=P[p] if p>=0 else -1
    elif op==15:char=32 if rank==82 else 64+rank if 1<=rank<=26 else 197 if rank==27 else 196 if rank==28 else 214 if rank==29 else -1
    else:char=P[rank-1] if 1<=rank<=len(P) else -1
   else:
    char=value
    if op==4:rank=1+(find(P,char)+masks[t%len(key)]+variant*t)%82
    elif op==15:rank=82 if char==32 else char-64 if 65<=char<=90 else 27 if char==197 else 28 if char==196 else 29
    else:rank=1+find(P,char)
    out[t]=D[rank]
   if decrypt and stop and (find(np.array(list(range(65,91))+([32] if m==27 else [32,197,196,214]),np.int64),char)<0):break
   if op in (0,1,3,15):
    D[0],D[rank]=D[rank],D[0]
    if op in (0,1,15):D=D[bank[0]]
   elif op==2:D[:rank+1]=D[:rank+1][::-1]
   elif op==4:
    v=D[rank]
    for j in range(rank,0,-1):D[j]=D[j-1]
    D[0]=v
   elif op==14:
    # Same swap-or-not action k=rank; fixed points except literal hash-selected pairs.
    bs=utf8(key);msg=np.empty(len(bs)+3,np.int64);msg[:len(bs)]=bs;msg[len(bs)]=0;msg[len(bs)+1]=rank;nxt=D.copy()
    for i in range(83):
     y=(rank-i)%83;sw=False
     if i!=y:
      if i==0 or y==0:sw=True
      else:
       msg[-1]=max(i,y);h=sha256(msg);sw=bool((h[0]>>24)&1)
     nxt[i]=D[y if sw else i]
    D=nxt
   if not decrypt:continue
  valid=(65<=char<=90) or char==32 or (m==30 and char in (197,196,214))
  if valid:out[t]=char
  elif stop:break
 return out,True

@njit(cache=True)
def extscore(key,op,m,variant,wires,lens,previous,models):
 scores=np.zeros(2,np.float64);valid=0;init=extinit(key,op,m,max(lens),variant)
 if not init[-1]:return -1e100,0,False
 for j in range(9):
  chars,ok=extcrypt(wires[j,:lens[j]],previous[j],key,op,m,variant,True,True,init)
  a=b=30
  for ch in chars:
   c=ordchar(ch)
   if c<0:scores[0]-=20;scores[1]-=20;a=b=30
   else:valid+=1;scores[0]+=models[0,a,b,c];scores[1]+=models[1,a,b,c];a,b=b,c
 return max(scores[0],scores[1])/sum(lens),valid,True

@njit(cache=True)
def extscreen(flat,offsets,op,m,variant,wires,lens,previous,models,target=-1e101):
 heap=[(-1e101,-1,0)];heap.pop();above=equal=supported=passing=0
 for i in range(len(offsets)-1):
  score,valid,ok=extscore(flat[offsets[i]:offsets[i+1]],op,m,variant,wires,lens,previous,models)
  if not ok:continue
  supported+=1
  if score>target+1e-10:above+=1
  if abs(score-target)<=1e-10:equal+=1
  if valid==sum(lens):passing+=1
  item=(score,i,valid)
  if len(heap)<200:heapq.heappush(heap,item)
  elif item>heap[0]:heapq.heapreplace(heap,item)
 return heap,above,equal,supported,passing

def reference(op,key,m,text,previous,decrypt=False):
 P=''.join(dict.fromkeys(key+P82));D=list(derive(np.array([ord(c) for c in key],np.int64),0));base=AZ='ABCDEFGHIJKLMNOPQRSTUVWXYZ';fi=base+' ÅÄÖ';small=base+' ' if m==27 else fi
 if op in (0,1,2,3,4):
  P=''.join(dict.fromkeys(c for c in key if c in (fi if op==0 else P82)))+''.join(c for c in (fi if op==0 else P82) if c not in key)
  if op in (0,1):
   n=defs('tier1_keyword_shared_swap_deck.py',['step','encode_ranks','encode_text','decode']);B=[0]+sorted(range(1,83),key=lambda i:(ord(key[(i-1)%len(key)]),i))
   return n['decode'](text,D,P,B)['plain'] if decrypt else n['encode_text'](text,D,P,B)[0]
  if op==2:
   n=defs('tier1_prefix_flip_hold_deck.py',['copy','step','encode_ranks','encode_text','decode']);start={'D':D,'t':0}
   return n['decode'](text,start,P)['plain'] if decrypt else n['encode_text'](text,start,P)[0]
  if op==3:
   n=defs('tier1_rc4_hold_deck.py',['ksa','copy','shuffle','encode_ranks','encode_text','decode']);bs=list(key.encode());start={'D':n['ksa'](bs),'t':0,'j':0}
   return n['decode'](text,start,bs,P)['plain'] if decrypt else n['encode_text'](text,start,bs,P)[0]
  n=defs('tier1_keyword_rank_deck.py',['key_masks','distance_for','encrypt','decrypt'],{'UNKNOWN':'�'})
  return list(n['decrypt'](text,D,P,0,n['key_masks'](key,P),0)['plaintext']) if decrypt else n['encrypt'](text,D,P,0,n['key_masks'](key,P),0)
 if op in (5,6):
  n=defs('tier1_hutton_gap.py',['initial','clone','encode_from','encode','decode'],{'KEY':key,'P':P82,'SHIFTS':[1+P82.index(c) for c in key],'UNKNOWN':'�','INVALID':'�'})
  if op==6:
   # Exact AST feedback transform of original Hutton2 adapter.
   raw=(ROOT/'scripts/tier1_hutton_gap.py').read_text('utf-8-sig');tr=ast.parse(raw);nodes=[x for x in tr.body if isinstance(x,ast.FunctionDef) and x.name in ('initial','clone','encode_from','encode','decode')]
   class F(ast.NodeTransformer):
    def visit_Subscript(self,node):
     if isinstance(node.value,ast.Name) and node.value.id=='SHIFTS':return ast.copy_location(ast.BinOp(left=node,op=ast.Add(),right=ast.parse("1+P.index(state['A'][0])",mode='eval').body),node)
     return self.generic_visit(node)
   tree=F().visit(ast.Module(body=nodes,type_ignores=[]));exec(compile(ast.fix_missing_locations(tree),'hutton2[pure]','exec'),n)
  return list(n['decode']([previous]+list(text))['full']) if decrypt else n['encode'](text,previous)[1:]
 if op in (7,9,13):
  P=''.join(dict.fromkeys(c for c in key if c in fi))+''.join(c for c in fi if c not in key);palette=list(range(1,16))+list(range(68,83)) if op in (7,13) else sorted(range(1,83),key=lambda i:(ord(key[(i-1)%len(key)]),i))[:30]
  inv={v:i for i,v in enumerate(D)};prev=inv[previous];a=1+sum(map(ord,key))%82;out=[]
  for value in text:
   if decrypt:
    now=inv[value];r=(now-prev)*(pow(a,-1,83) if op==13 else 1)%83;token=palette.index(r) if r in palette else -1;out.append(P[token] if token>=0 else None);prev=now
    if op==13 and token<0:break
   else:
    token=P.index(value);r=palette[token];prev=(prev+a*r if op==13 else prev+r)%83;out.append(D[prev])
   if op==13:
    z=token+1 if token<15 else token-30;a=a*pow(2,z,83)%83
  return out
 if op==8:
  P=small;rho={v:i for i,v in enumerate(list(derive(np.array([ord(c) for c in key],np.int64),1)))};inv={v:i for i,v in enumerate(D)};forbidden={(inv[c]-rho[c])%83 for c in range(83)};offsets=[q for q in range(83) if q not in forbidden][:m];prev=previous;out=[]
  for value in text:
   if decrypt:q=(inv[value]-rho[prev])%83;out.append(P[offsets.index(q)] if q in offsets else None);prev=value
   else:prev=D[(rho[prev]+offsets[P.index(value)])%83];out.append(prev)
  return out
 if op==10:
  n=defs('tier1_small_chaocipher.py',['unique','books','pin_right','standard_update','encrypt_ids','decode_ids'],{'SIZE':83,'MID':41,'RESERVED':82});L,R=n['books'](key,small)
  return [small[i] if i<m else None for i in n['decode_ids'](text,L,R)[0]] if decrypt else n['encrypt_ids']([small.index(c) for c in text],L,R)[0]
 if op==11:
  n=defs('tier1_compact_ring_chaocipher.py',['rotate','canonical','update','books','encode','decode']);L,R=n['books'](key,small)
  return list(n['decode'](text,L,R)[0]) if decrypt else n['encode'](text,L,R)[0]
 if op==12:
  n=defs('tier1_plaintext_feedback_autokey.py',['decode','encode']);inv=[D.index(c) for c in range(83)];primer=[P82.index(c) for c in key]
  return [P82[p] if p is not None else None for p in n['decode']([previous]+list(text),inv,primer)[0]] if decrypt else n['encode']([P82.index(c) for c in text],D,primer,previous)[1:]
 if op==14:
  n=defs('tier1_swap_or_not_literal.py',['base','should_swap','bank','update','encode','decode']);acts=n['bank'](key,m)
  return [small[p] for p in n['decode'](text,D,acts)[0]] if decrypt else n['encode']([small.index(c) for c in text],D,acts,key)[0]
 if op==15:
  n=defs('tier1_sparse_faro_literal.py',['encode','decode'],{'READ':{i+1:c for i,c in enumerate('ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ')}|{82:' '},'RANK':{c:i+1 for i,c in enumerate('ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ')}|{' ':82}})
  h=defs('tier1_header_iv_ksa.py',['update'],{'Q':[0]+[v for i in range(1,42) for v in (i,i+41)]})
  return list(n['decode'](text,D,h)['prefix']) if decrypt else n['encode'](text,D,h)[0]
 raise ValueError(op)

def prepare():
 records=[];key='AMBIDEXTROUSLY';ko=np.array([ord(c) for c in key],np.int64);text='THE EYES RETURN TO THE WORLD'
 for op,name in enumerate(EXTRAS):
  m=30 if op in (0,7,9,13,15) else 27
  for previous in (0,37):
   wire=reference(op,key,m,text,previous);observed,ok=extcrypt(np.array([ord(c) for c in text],np.int64),previous,ko,op,m,0,False,False)
   assert ok and wire==observed.tolist(),(name,'encrypt',wire,observed)
   chars,ok=extcrypt(np.array(wire,np.int64),previous,ko,op,m,0,True,False);assert chars.tolist()==list(map(ord,text)),(name,'roundtrip',chars)
   ref=reference(op,key,m,wire,previous,True);assert ''.join(ref)==text,(name,'reference decode',ref)
  records.append(dict(family=name,op=op,m=m,variant=0,source=SOURCES[name],source_sha256=main.sha((ROOT/'scripts'/SOURCES[name]).read_bytes()),source_bytes=(ROOT/'scripts'/SOURCES[name]).stat().st_size,controls='Two reset/outer predecessor natural-text comparisons against named pure historical functions; exact encryption/decryption.',frames=['c0_metadata','body16'],key_usage='Exact historical literal key normalization/derivation only; no new usage variants. Complete82 carrier outputs outside EN27/FI30 remain invalid.',Eye_reads=0))
 main.save('EXTRA_PROTOCOL.json',dict(records=records,script_sha256=main.sha(Path(__file__).read_bytes()),key_list=main.load('WORD_SOURCES.json')['sources']['keys'],Eye_reads=0));print('Extra controls passed',flush=True)

def synthetic(op,m):
 c=next(c for c in main.load('generated/CONFIGS.json') if c['family']=='cyclic_gak' and c['usage']=='passphrase' and c['alphabet_name']=='EN27' and c['frame']=='c0_metadata')
 _,texts=main.synthetic(c,'AMBIDEXTROUSLY');key='AMBIDEXTROUSLY';messages={}
 for name,text in zip(['east1','west1','east2','west2','east3','west3','east4','west4','east5'],texts):messages[name]=[0]+reference(op,key,m,text,0)
 return messages

def calibrate():
 main.setup();models=np.load(GEN/'ngrams.npy');keys=(GEN/'keys.txt').read_text('utf8').splitlines();flat,offsets=main.pack(keys)
 for r in main.load('EXTRA_PROTOCOL.json')['records']:
  name=r['family'];op=r['op'];m=r['m'];main.guard();path=OUT/('CALIBRATION_'+name+'.json')
  if path.exists():continue
  messages=synthetic(op,m);wires,lens,previous=main.openings(messages,'c0_metadata');target,valid,ok=extscore(np.array(list(map(ord,'AMBIDEXTROUSLY')),np.int64),op,m,0,wires,lens,previous,models);assert ok and valid==sum(lens),(name,target,valid)
  begin=time.monotonic();top,above,equal,supported,passing=extscreen(flat,offsets,op,m,0,wires,lens,previous,models,target)
  rec=dict(family=name,planted_key='AMBIDEXTROUSLY',rank=above+1,higher_score_keys=above,tied_top_score_keys=equal,enumerated_dictionary_keys=len(keys),supported_keys=supported,complete_opening_keys=passing,seconds=time.monotonic()-begin,passed=above==0 and equal>0,top_keys=[dict(key=keys[i],score=s,valid_slots=v) for s,i,v in sorted(top,reverse=True)[:10]],Eye_reads=0,gate_credit=0)
  main.save('CALIBRATION_'+name+'.json',rec);print(json.dumps({k:v for k,v in rec.items() if k!='top_keys'}),flush=True)

def run(name):
 main.guard();proto=main.load('EXTRA_PROTOCOL.json');assert proto['script_sha256']==main.sha(Path(__file__).read_bytes());r=next(x for x in proto['records'] if x['family']==name);assert main.load('CALIBRATION_'+name+'.json')['passed']
 models=np.load(GEN/'ngrams.npy');keys=(GEN/'keys.txt').read_text('utf8').splitlines();flat,offsets=main.pack(keys);raw=(ROOT/main.old.EYE).read_bytes();assert main.sha(raw)==main.old.EYE_SHA;messages={n:v['values'] for n,v in json.loads(raw)['messages'].items()};receipts=[];tops=[]
 for frame in r['frames']:
  main.guard();id='X%02d_%s'%(r['op'],frame);wires,lens,previous=main.openings(messages,frame);begin=time.monotonic();top,_,_,supported,passing=extscreen(flat,offsets,r['op'],r['m'],r['variant'],wires,lens,previous,models)
  entries=[dict(config=id,family=name,key=keys[i],key_index=i,score=s,valid_slots=v,frame=frame) for s,i,v in sorted(top,reverse=True)];rec=dict(family=name,config=id,nominal_keys=len(keys),supported_keys=supported,unsupported_keys=len(keys)-supported,all_openings_valid_keys=passing,seconds=time.monotonic()-begin);main.save('generated/TOP_'+id+'.json',dict(receipt=rec,top=entries));receipts.append(rec);tops+=entries;print(json.dumps(rec),flush=True)
 main.save('RESULT_'+name+'.json',dict(family=name,configurations=len(receipts),settings=receipts,nominal_key_settings=sum(x['nominal_keys'] for x in receipts),supported_key_settings=sum(x['supported_keys'] for x in receipts),all_openings_valid_keys=sum(x['all_openings_valid_keys'] for x in receipts)))
 main.save('generated/FAMILY_TOP_'+name+'.json',sorted(tops,key=lambda x:-x['score'])[:200])

if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('mode',choices=['prepare','calibrate','run']);p.add_argument('--family');a=p.parse_args()
 if a.mode=='run':run(a.family)
 else:globals()[a.mode]()
