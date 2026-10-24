"""Remaining pre-existing literal block and seeded cipher ports."""
import sys,json,time,heapq,ast,math,zlib
from pathlib import Path
import dictionary_key_sweep as main
import dictionary_extra_families as ex
from dictionary_cipher_core import njit,np,derive,find,utf8,ordchar
ROOT=main.ROOT;OUT=main.OUT;GEN=main.GEN
NAMES=['printable_cyclic','printable_insertion','shear_blocks','rectangle_pairs','four_square','mixed_radix','lag_rank_hold','equal_packet_hold','game_seeded_cyclic','game_seeded_xgak','chameleon']
SOURCES=['tier1_printable_keyword_autokey.py','tier1_printable_keyword_deck.py','tier1_keyword_shear_blocks.py','tier1_keyword_rectangle_pairs.py','tier1_four_square_gap.py','tier1_keyword_mixed_radix.py','tier1_lag_rank_hold_deck.py','tier1_equal_packet_hold_deck.py','tier1_game_seeded_keyword_autokey.py','tier1_game_seeded_xgak.py','tier1_chameleon_gap.py']
P82=ex.P82;P82C=ex.P82C
PACKET='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789ÅÄÖåäö.,:;!?\'-"()/= '
PACKETC=np.array(list(map(ord,PACKET)),np.int64)
@njit(cache=True)
def crc(data,bzip):
 c=0xffffffff
 if bzip:
  for b in data:
   c^=b<<24
   for _ in range(8):c=((c<<1)^(0x04c11db7 if c&0x80000000 else 0))&0xffffffff
 else:
  for b in data:
   c^=b
   for _ in range(8):c=(c>>1)^(0xedb88320 if c&1 else 0)
 return c^0xffffffff
@njit(cache=True)
def modpower(a,e,m):
 r=1
 while e:
  if e&1:r=r*a%m
  a=a*a%m;e//=2
 return r
@njit(cache=True)
def seedof(key,variant):
 literal=key.copy()
 if variant%2==0:
  for i in range(len(literal)):
   if 65<=literal[i]<=90 or literal[i] in (197,196,214):literal[i]+=32
 return 1+crc(utf8(literal),variant>=2)%2147483646
@njit(cache=True)
def remove_sample(seed,exclude=-1):
 n=83 if exclude<0 else 82;pool=np.empty(n,np.int64);j=0
 for i in range(83):
  if i!=exclude:pool[j]=i;j+=1
 out=np.empty(n,np.int64);state=seed
 for i in range(n):
  state=16807*state%2147483647;size=n-i;j=int(float(size)*(float(state)*4.656612875e-10));out[i]=pool[j]
  for k in range(j,size-1):pool[k]=pool[k+1]
 return out,state
@njit(cache=True)
def linit(key,op,variant,header):
 D=derive(key,0);P=ex.inventory(key,1);params=np.zeros(4,np.int64);rows=np.zeros((83,83),np.int64)
 if op==0 and variant==0:P=P82C.copy()
 if op==1 and variant==0:P=P82C.copy()
 if op==2:
  params[0]=sum(key[::2])%82;params[1]=sum(key[1::2])%82
 if op==4 or op==10:P=P82C.copy()
 if op==7:P=PACKETC.copy()
 if op in (8,9):
  seed=seedof(key,variant);params[0]=seed
  if op==8:
   D=np.arange(83,dtype=np.int64);state=seed
   for i in range(82,0,-1):
    state=16807*state%2147483647;j=int(float(i+1)*(float(state)*4.656612875e-10));D[i],D[j]=D[j],D[i]
   P=ex.inventory(key,0)
  else:D,_=remove_sample(seed);P=ex.inventory(key,0)
 inv=np.empty(83,np.int64)
 for i in range(83):inv[D[i]]=i
 if op==10:
  bs=utf8(key);A=np.arange(82,dtype=np.int64);j=0
  for i in range(82):j=(j+i+bs[i%len(bs)])%82;A[i],A[j]=A[j],A[i]
  for i in range(82):rows[0,A[i]]=A[(i+1)%82]
  S=A.copy();j=0
  for i in range(82):j=(j+i+inv[header[i%16]]%82)%82;S[i],S[j]=S[j],S[i]
  rows[1,:82]=S
 return D,inv,P,params,rows
@njit(cache=True)
def lcrypt(data,previous,key,op,variant=0,decrypt=True,stop=True,prepared=None,header=np.zeros(16,np.int64)):
 state=linit(key,op,variant,header) if prepared is None else prepared
 D,inv,P,params,rows=state;D=D.copy();S=rows[1,:82].copy();clock=0;oldrank=0;out=np.full(len(data),-1,np.int64);prev=inv[previous]
 digits=np.full(len(data),-1,np.int64)
 if op in (2,3,4,5):
  for i in range(len(data)):
   if decrypt:
    now=inv[data[i]] if op!=4 else data[i];pr=prev if op!=4 else previous;q=(now-pr)%83;digits[i]=q-1 if q else -1;prev=now;previous=now
   else:digits[i]=find(P,data[i]) if op!=4 else find(P82C,data[i])
  vals=np.full(len(data),-1,np.int64)
  block=variant if op==5 else 2
  if op==5 and block==0:block=2
  mixed=ex.inventory(key,1)
  for i in range(0,len(data),block):
   n=min(block,len(data)-i)
   if np.any(digits[i:i+n]<0):continue
   if op==2:
    if n==1:vals[i]=digits[i]
    else:
     a=params[0];b=params[1];u=digits[i];v=digits[i+1]
     if decrypt:vals[i]=((1+a*b)*u-a*v)%82;vals[i+1]=(-b*u+v)%82
     else:vals[i]=(u+a*v)%82;vals[i+1]=(b*u+(1+a*b)*v)%82
   elif op==3:
    if n==1:vals[i]=digits[i]
    else:
     a=digits[i];b=digits[i+1];ra=a//41;ca=a%41;rb=b//41;cb=b%41
     if ra==rb:step=-1 if decrypt else 1;vals[i]=ra*41+(ca+step)%41;vals[i+1]=rb*41+(cb+step)%41
     elif ca==cb:vals[i]=(1-ra)*41+ca;vals[i+1]=(1-rb)*41+cb
     else:vals[i]=ra*41+cb;vals[i+1]=rb*41+ca
   elif op==4:
    if n==1:vals[i]=find(mixed,P82C[digits[i]]) if decrypt else find(P82C,mixed[digits[i]])
    else:
     if decrypt:
      a=find(mixed,P82C[digits[i]]);b=find(mixed,P82C[digits[i+1]]);vals[i]=(a//41)*41+b%41;vals[i+1]=(b//41)*41+a%41
     else:
      a=digits[i];b=digits[i+1];vals[i]=find(P82C,mixed[(a//41)*41+b%41]);vals[i+1]=find(P82C,mixed[(b//41)*41+a%41])
   else:
    if decrypt:
     total=0
     for j in range(n):total=total*82+digits[i+j]
     A=total//(41**n);B=total%(41**n)
     for j in range(n-1,-1,-1):vals[i+j]=41*(A%2)+(B%41);A//=2;B//=41
    else:
     A=B=0
     for j in range(n):A=A*2+digits[i+j]//41;B=B*41+digits[i+j]%41
     total=A*(41**n)+B
     for j in range(n-1,-1,-1):vals[i+j]=total%82;total//=82
  if decrypt:
   for i in range(len(data)):
    char=P[vals[i]] if vals[i]>=0 else -1
    if char<0 or not(65<=char<=90 or char in (32,197,196,214)):
     if stop:break
    else:out[i]=char
  else:
   prev=inv[previous] if op!=4 else previous
   # previous was unchanged in encryption digit conversion.
   for i in range(len(data)):
    prev=(prev+1+vals[i])%83;out[i]=D[prev] if op!=4 else prev
  return out,True
 for t in range(len(data)):
  value=data[t];char=-1
  if op in (0,8):
   palette=np.array(list(range(1,16))+list(range(68,83)),np.int64) if op==8 else np.arange(1,83,dtype=np.int64)
   if decrypt:
    now=inv[value];q=(now-prev)%83;token=find(palette,q);char=P[token] if token>=0 else -1;prev=now
   else:
    token=find(P,value);prev=(prev+palette[token])%83;out[t]=D[prev];continue
  elif op==10:
   clock=rows[0,clock]
   if decrypt:
    now=inv[value];q=(now-prev)%83;prev=now
    if q==0:break
    v=find(S,q-1);p=find(S,v);char=P82C[p]
   else:p=find(P82C,value);v=S[p];q=S[v];prev=(prev+1+q)%83;out[t]=D[prev]
   S[v],S[clock]=S[clock],S[v]
   if not decrypt:continue
  else:
   if decrypt:
    rank=find(D,value)
    if op==9:
     token=-1
     for j in range(30):
      if rank==1+81*j//29:token=j;break
     char=P[token] if token>=0 else -1
    else:char=P[rank-1] if 1<=rank<=len(P) else -1
   else:rank=1+81*find(P,value)//29 if op==9 else 1+find(P,value);out[t]=D[rank]
   if decrypt and stop and not (65<=char<=90 or char in (32,197,196,214)):break
   if op==1:
    v=D[rank]
    for j in range(rank,0,-1):D[j]=D[j-1]
    D[0]=v
   elif op==6:
    D[0],D[rank]=D[rank],D[0];tail=D[1:].copy()
    for j in range(82):D[1+j]=tail[(j+oldrank)%82]
    oldrank=rank
   elif op==7:
    if rank==0:break
    D[0],D[rank]=D[rank],D[0];tail=D[1:].copy();pos=1
    blocks=(82+rank-1)//rank
    for b in range(blocks-1,-1,-1):
     for j in range(b*rank,min((b+1)*rank,82)):D[pos]=tail[j];pos+=1
   elif op==9:
    # Exact jump to the old sequential generator's row-r start; no guessed rows.
    seed=params[0];start=seed*modpower(16807,83+82*rank,2147483647)%2147483647;tail,_=remove_sample(start,rank);q=np.concatenate((np.array([rank],np.int64),tail));D=D[q]
   if not decrypt:continue
  valid=65<=char<=90 or char in (32,197,196,214)
  if valid:out[t]=char
  elif stop:break
 return out,True

@njit(cache=True)
def lscore(key,op,variant,wires,lens,previous,headers,models):
 scores=np.zeros(2,np.float64);valid=0
 init=linit(key,op,variant,headers[0])
 for j in range(9):
  state=linit(key,op,variant,headers[j]) if op==10 else init
  chars,ok=lcrypt(wires[j,:lens[j]],previous[j],key,op,variant,True,True,state,headers[j]);a=b=30
  for ch in chars:
   c=ordchar(ch)
   if c<0:scores[0]-=20;scores[1]-=20;a=b=30
   else:valid+=1;scores[0]+=models[0,a,b,c];scores[1]+=models[1,a,b,c];a,b=b,c
 return max(scores[0],scores[1])/sum(lens),valid,True
@njit(cache=True)
def lscreen(flat,offsets,op,variant,wires,lens,previous,headers,models,target=-1e101):
 heap=[(-1e101,-1,0)];heap.pop();above=equal=supported=passing=0
 for i in range(len(offsets)-1):
  score,valid,ok=lscore(flat[offsets[i]:offsets[i+1]],op,variant,wires,lens,previous,headers,models);supported+=1
  if score>target+1e-10:above+=1
  if abs(score-target)<=1e-10:equal+=1
  if valid==sum(lens):passing+=1
  item=(score,i,valid)
  if len(heap)<200:heapq.heappush(heap,item)
  elif item>heap[0]:heapq.heapreplace(heap,item)
 return heap,above,equal,supported,passing

def reference(op,key,text,previous,decrypt=False,header=None):
 D=list(derive(np.array(list(map(ord,key)),np.int64),0));inv=[D.index(c) for c in range(83)];mixed=''.join(dict.fromkeys(key+P82))
 if op in (0,1):
  if op==0:
   P=P82;n=main.old.CORE['deck'];h=ex.defs('tier1_keyword_autokey.py',['decrypt','encrypt']);codes=h['decrypt']([previous]+list(text),inv,inv[previous],1)[1:] if decrypt else [P.index(c)+1 for c in text]
   return [P[c-1] if c else None for c in codes] if decrypt else h['encrypt'](codes,D,inv[previous],1)
  h=ex.defs('tier1_printable_keyword_deck.py',['encrypt','decrypt'],{'UNKNOWN':'�'});return list(h['decrypt'](text,D,P82,0)['plaintext']) if decrypt else h['encrypt'](text,D,P82,0)
 if op in (2,3,4,5):
  P=P82 if op==4 else mixed;vals=[P.index(c) for c in text] if not decrypt else []
  if op==2:
   h=ex.defs(SOURCES[op],['parameters','pair_encode','pair_decode','transform']);a,b=h['parameters'](key)
   if decrypt:digits=[(inv[c]-inv[p])%83-1 for p,c in zip([previous]+list(text),text)];res=h['transform'](digits,a,b,True);return [P[z] for z in res]
   qs=h['transform'](vals,a,b)
  elif op==3:
   h=ex.defs(SOURCES[op],['pair','transform']);qs=h['transform'](vals,1) if not decrypt else h['transform']([(inv[c]-inv[p])%83-1 for p,c in zip([previous]+list(text),text)],-1)
   if decrypt:return [P[z] for z in qs]
  elif op==4:
   h=ex.defs(SOURCES[op],['pair_forward','pair_inverse','inner']);qs=h['inner'](vals,P,mixed) if not decrypt else h['inner']([(c-p)%83-1 for p,c in zip([previous]+list(text),text)],P,mixed,True)
   if decrypt:return [P[z] for z in qs]
  else:
   h=ex.defs(SOURCES[op],['pack','unpack','fractionate','unfractionate','pack_blocks','inverse_blocks']);qs=h['pack_blocks'](vals,2) if not decrypt else h['inverse_blocks']([(inv[c]-inv[p])%83-1 for p,c in zip([previous]+list(text),text)],2)[0]
   if decrypt:return [P[z] for z in qs]
  out=[];prev=inv[previous] if op!=4 else previous
  for q in qs:prev=(prev+q+1)%83;out.append(D[prev] if op!=4 else prev)
  return out
 if op in (6,7):
  P=mixed if op==6 else PACKET;d=D[:];prev=0;out=[]
  for v in text:
   r=d.index(v) if decrypt else P.index(v)+1
   out.append(P[r-1] if decrypt and r else None if decrypt else d[r]);d[0],d[r]=d[r],d[0]
   if op==6:tail=d[1:];d=[d[0]]+tail[prev:]+tail[:prev];prev=r
   else:packets=[d[1:][j:j+r] for j in range(0,82,r)];d=[d[0]]+[x for pack in reversed(packets) for x in pack]
  return out
 if op in (8,9):
  h=ex.defs('tier1_game_seeded_keyword_autokey.py',['crc_bzip2','draw','shuffled_alphabet'],{'P':2147483647,'A':16807,'SCALE':4.656612875e-10});seed=1+(zlib.crc32(key.lower().encode())&0xffffffff)%2147483646
  if op==8:
   D=list(h['shuffled_alphabet'](seed));P=''.join(dict.fromkeys(key+ex.BASE30));palette=list(range(1,16))+list(range(68,83));inv=[D.index(c) for c in range(83)];prev=inv[previous];out=[]
   for value in text:
    if decrypt:now=inv[value];q=(now-prev)%83;out.append(P[palette.index(q)] if q in palette else None);prev=now
    else:prev=(prev+palette[P.index(value)])%83;out.append(D[prev])
   return out
  h2=ex.defs('tier1_game_seeded_xgak.py',['removal_shuffle','expand']);D,rows,_=h2['expand'](seed,{'A':16807,'P':2147483647,'draw':h['draw']});D=list(D);P=''.join(dict.fromkeys(key+ex.BASE30));out=[]
  for value in text:
   palette=[1+81*j//29 for j in range(30)];r=D.index(value) if decrypt else palette[P.index(value)];out.append(P[palette.index(r)] if decrypt and r in palette else None if decrypt else D[r]);D=[D[i] for i in rows[r]]
  return out
 if op==10:
  h=ex.defs('tier1_chameleon_gap.py',['shuffle','make','init','step_encode','step_decode']);mod=h['make'](key,{'alphabet':lambda word,kind:D,'invert':lambda d:inv});st,_=h['init'](mod,header);prev=inv[previous];out=[]
  for value in text:
   if decrypt:now=inv[value];q=(now-prev)%83;out.append(P82[h['step_decode'](q-1,st,mod['J'])]);prev=now
   else:q=h['step_encode'](P82.index(value),st,mod['J']);prev=(prev+1+q)%83;out.append(D[prev])
  return out
 raise ValueError(op)

def prepare():
 main.setup();key='AMBIDEXTROUSLY';ko=np.array(list(map(ord,key)),np.int64);text='THE EYES RETURN TO THE WORLD';records=[];header=list(range(16))
 for op,name in enumerate(NAMES):
  variant=2 if op==5 else 0
  for previous in (0,37):
   expected=reference(op,key,text,previous,False,header);observed,ok=lcrypt(np.array(list(map(ord,text)),np.int64),previous,ko,op,variant,False,False,header=np.array(header,np.int64));assert expected==observed.tolist(),(name,'encrypt',expected,observed)
   got,ok=lcrypt(np.array(expected,np.int64),previous,ko,op,variant,True,False,header=np.array(header,np.int64));assert got.tolist()==list(map(ord,text)),(name,'roundtrip',got)
   assert ''.join(reference(op,key,expected,previous,True,header))==text
  records.append(dict(family=name,op=op,variant=variant,source=SOURCES[op],source_sha256=main.sha((ROOT/'scripts'/SOURCES[op]).read_bytes()),frames=['header16_IV'] if op==10 else ['c0_metadata','body16'],controls=2,Eye_reads=0,key_usage='Exact historical baseline literal derivation; carriers keep original positions, only English/Finnish uppercase letters and SPACE valid.'))
 main.save('LEGACY_PROTOCOL.json',dict(script_sha256=main.sha(Path(__file__).read_bytes()),records=records,key_list=main.load('WORD_SOURCES.json')['sources']['keys'],Eye_reads=0));print('Legacy controls passed',flush=True)

def packet(messages,frame):
 f='body16' if frame=='header16_IV' else frame;wire,lens,prev=main.openings(messages,f);headers=np.array([messages[n][:16] for n in ['east1','west1','east2','west2','east3','west3','east4','west4','east5']],np.int64);return wire,lens,prev,headers

def calibrate():
 main.setup();models=np.load(GEN/'ngrams.npy');keys=(GEN/'keys.txt').read_text('utf8').splitlines();flat,offsets=main.pack(keys);c=next(c for c in main.load('generated/CONFIGS.json') if c['family']=='cyclic_gak' and c['usage']=='passphrase' and c['alphabet_name']=='EN27' and c['frame']=='c0_metadata');_,texts=main.synthetic(c,'AMBIDEXTROUSLY');key='AMBIDEXTROUSLY'
 for r in main.load('LEGACY_PROTOCOL.json')['records']:
  name=r['family'];op=r['op'];variant=r['variant'];main.guard()
  if (OUT/('CALIBRATION_'+name+'.json')).exists():continue
  messages={}
  for n,text in zip(['east1','west1','east2','west2','east3','west3','east4','west4','east5'],texts):
   header=list(range(16));previous=header[-1] if op==10 else 0;body=text[:len(text)-15] if op==10 else text;messages[n]=(header if op==10 else [0])+reference(op,key,body,previous,False,header)
  wires,lens,previous,headers=packet(messages,r['frames'][0]);target,valid,ok=lscore(np.array(list(map(ord,key)),np.int64),op,variant,wires,lens,previous,headers,models);assert ok and valid==sum(lens),(name,target,valid)
  begin=time.monotonic();top,above,equal,supported,passing=lscreen(flat,offsets,op,variant,wires,lens,previous,headers,models,target)
  rec=dict(family=name,planted_key=key,rank=above+1,higher_score_keys=above,tied_top_score_keys=equal,enumerated_dictionary_keys=len(keys),supported_keys=supported,complete_opening_keys=passing,seconds=time.monotonic()-begin,passed=above==0 and equal>0,top_keys=[dict(key=keys[i],score=s,valid_slots=v) for s,i,v in sorted(top,reverse=True)[:10]],Eye_reads=0,gate_credit=0);main.save('CALIBRATION_'+name+'.json',rec);print(json.dumps({k:v for k,v in rec.items() if k!='top_keys'}),flush=True)

def run(name):
 main.guard();proto=main.load('LEGACY_PROTOCOL.json');assert proto['script_sha256']==main.sha(Path(__file__).read_bytes());r=next(x for x in proto['records'] if x['family']==name);assert main.load('CALIBRATION_'+name+'.json')['passed'];keys=(GEN/'keys.txt').read_text('utf8').splitlines();flat,offsets=main.pack(keys);models=np.load(GEN/'ngrams.npy');raw=(ROOT/main.old.EYE).read_bytes();assert main.sha(raw)==main.old.EYE_SHA;messages={n:v['values'] for n,v in json.loads(raw)['messages'].items()};receipts=[];tops=[]
 for frame in r['frames']:
  main.guard();id='L%02d_%s'%(r['op'],frame);wires,lens,previous,headers=packet(messages,frame);begin=time.monotonic();top,_,_,supported,passing=lscreen(flat,offsets,r['op'],r['variant'],wires,lens,previous,headers,models);entries=[dict(config=id,family=name,key=keys[i],key_index=i,score=s,valid_slots=v,frame=frame) for s,i,v in sorted(top,reverse=True)];rec=dict(family=name,config=id,nominal_keys=len(keys),supported_keys=supported,all_openings_valid_keys=passing,seconds=time.monotonic()-begin);main.save('generated/TOP_'+id+'.json',dict(receipt=rec,top=entries));receipts.append(rec);tops+=entries;print(json.dumps(rec),flush=True)
 main.save('RESULT_'+name+'.json',dict(family=name,configurations=len(receipts),settings=receipts,nominal_key_settings=sum(x['nominal_keys'] for x in receipts),supported_key_settings=sum(x['supported_keys'] for x in receipts),all_openings_valid_keys=sum(x['all_openings_valid_keys'] for x in receipts)));main.save('generated/FAMILY_TOP_'+name+'.json',sorted(tops,key=lambda x:-x['score'])[:200])
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('mode',choices=['prepare','calibrate','run']);p.add_argument('--family');a=p.parse_args()
 if a.mode=='run':run(a.family)
 else:globals()[a.mode]()
