"""Dictionary extension of the exact existing Mnemonica-based literal engines."""
import json,time,heapq,random
import dictionary_key_sweep as main
import purho_card_magic as old
from dictionary_cipher_core import njit,np,derive,find,alphabet,solround,cut,xgak_action,ordchar
ROOT=main.ROOT;OUT=main.OUT;GEN=main.GEN
FAMILIES=list(old.FAMILIES)
@njit(cache=True)
def crypt(data,previous,key,op,m,pal,decrypt,stop,static):
 physical,acts,groups=static;labels=derive(key,0);D0=labels[physical];D=D0.copy();inv=np.empty(83,np.int64)
 for j in range(83):inv[D0[j]]=j
 R=np.array([1+j if pal==0 else 1+81*j//(m-1) for j in range(m)],np.int64);out=np.full(len(data),-1,np.int64);prev=inv[previous];L=np.arange(1,84,dtype=np.int64)
 if op in (8,9):
  L=D0+1
  for c in key:
   count=c-64 if 65<=c<=90 else 27 if c==197 else 28 if c==196 else 29
   L=solround(L);L=cut(L,count)
 for t in range(len(data)):
  value=data[t];token=-1
  if op==0:
   if decrypt:now=inv[value];r=(now-prev)%83;prev=now;token=find(R,r)
   else:prev=(prev+R[value])%83;out[t]=D0[prev];continue
  elif op in (8,9):
   for _ in range(1000):
    L=solround(L);k=min(L[min(L[0],82)],82)
    if k<=81:break
   if k>81:return out,False
   if decrypt:
    now=inv[value]
    if op==8:q=(now-prev)%83;prev=now;token=(q-1-k)%82 if q else -1
    else:token=(now-k)%82 if now!=82 else -1
   else:
    if op==8:prev=(prev+1+(value+k)%82)%83;out[t]=D0[prev]
    else:out[t]=D0[(value+k)%82]
    continue
  else:
   r=find(D,value) if decrypt else R[value];token=find(R,r)
   if decrypt and (token<0) and(op in (6,7) or stop):break
   if not decrypt:out[t]=D[r]
   if op==1:
    q=xgak_action(key,r,False);D[0],D[r]=D[r],D[0];D=np.concatenate((D[:1],D[q]))
   elif op in (6,7):D=D[acts[op,groups[op,m-27,token]]]
   else:D=D[acts[op,r]]
   if not decrypt:continue
  if 0<=token<m:out[t]=token
  elif stop:break
 return out,True
@njit(cache=True)
def score(key,op,m,pal,wires,lens,previous,models,static):
 scores=np.zeros(2,np.float64);valid=0;A=alphabet(m,key,0)
 for j in range(9):
  tokens,ok=crypt(wires[j,:lens[j]],previous[j],key,op,m,pal,True,True,static)
  if not ok:return -1e100,0,False
  a=b=30
  for token in tokens:
   if token<0:scores[0]-=20;scores[1]-=20;a=b=30
   else:c=A[token];valid+=1;scores[0]+=models[0,a,b,c];scores[1]+=models[1,a,b,c];a,b=b,c
 return max(scores[0],scores[1])/sum(lens),valid,True
@njit(cache=True)
def screen(flat,offsets,op,m,pal,wires,lens,previous,models,static,target=-1e101):
 heap=[(-1e101,-1,0)];heap.pop();above=equal=supported=passing=0
 for i in range(len(offsets)-1):
  s,v,ok=score(flat[offsets[i]:offsets[i+1]],op,m,pal,wires,lens,previous,models,static)
  if not ok:continue
  supported+=1
  if s>target+1e-10:above+=1
  if abs(s-target)<=1e-10:equal+=1
  if v==sum(lens):passing+=1
  item=(s,i,v)
  if len(heap)<200:heapq.heappush(heap,item)
  elif item>heap[0]:heapq.heapreplace(heap,item)
 return heap,above,equal,supported,passing

def setup():
 Sol,xcore=old.cores();decks=old.deck_menu();return Sol,xcore,decks

def config(op,m,pal,frame,key):
 return dict(deck='mnemonica/CDHS/append31',key_id='dictionary',key=key,family=FAMILIES[op],alphabet_name='EN27' if m==27 else 'FI30',palette='dense' if pal==0 else 'spread',frame=frame)

def static_data():
 Sol,xcore,decks=setup();acts=np.tile(np.arange(83,dtype=np.int64),(10,83,1));groups=np.zeros((10,4,30),np.int64)
 for op in range(2,8):
  for m in (27,30):
   e=old.Engine(config(op,m,0,'c0_metadata','AMBIDEXTROUSLY'),decks,Sol,xcore)
   if e.classes is not None:
    groups[op,m-27,:m]=e.classes
    for i,p in enumerate(e.shuffles):acts[op,i]=p
   else:acts[op]=np.array(e.actions,np.int64)
 return np.array(decks['mnemonica/CDHS/append31'],np.int64),acts,groups

def prepare():
 # Exact named cached PUBLIC card stack; no bulk source traversal.
 scope=dict(input_allowlist=['scripts/purho_card_magic.py','results/purho_card_magic_20261023/generated/public/MemoBinTester/workdir/mnemonica.txt'],deck='Existing mnemonica/CDHS/append31 only; no guessed stack or new cipher.',dictionary=main.load('WORD_SOURCES.json')['sources']['keys'],frames=['c0_metadata','body16'],alphabets=old.ALPHABETS,palettes=['dense','spread'],families=FAMILIES,script_sha256=main.sha(__import__('pathlib').Path(__file__).read_bytes()),old_source_sha256=main.sha((ROOT/'scripts/purho_card_magic.py').read_bytes()),Eye_reads=0)
 main.save('PURHO_DICTIONARY_PROTOCOL.json',scope)
 data=static_data();np.savez(GEN/'purho_static.npz',physical=data[0],acts=data[1],groups=data[2]);Sol,xcore,decks=setup();rng=random.Random(2026102305);count=0
 for op in range(10):
  for m in (27,30):
   for pal in (0,1):
    for key in ('AMBIDEXTROUSLY','KOLMISILMÄ'):
     c=config(op,m,pal,'c0_metadata',key);e=old.Engine(c,decks,Sol,xcore);text=e.A+e.A[:5];tokens=[e.A.index(ch) for ch in text];expected=e.crypt(tokens,False,37);observed,ok=crypt(np.array(tokens,np.int64),37,np.array(list(map(ord,key)),np.int64),op,m,pal,False,False,data);assert ok and expected==observed.tolist(),(c,expected,observed)
     decoded,ok=crypt(observed,37,np.array(list(map(ord,key)),np.int64),op,m,pal,True,False,data);assert decoded.tolist()==tokens
     wire=[rng.randrange(83) for _ in range(35)];raw=e.crypt(wire,True,37);wanted=[t if t is not None and 0<=t<m else -1 for t in raw];decoded,ok=crypt(np.array(wire,np.int64),37,np.array(list(map(ord,key)),np.int64),op,m,pal,True,False,data);assert wanted==decoded.tolist(),(c,'invalid',wanted,decoded);count+=1
 scope['static_sha256']=main.sha((GEN/'purho_static.npz').read_bytes());scope['public_stack_sha256']=main.sha((old.GEN/'public/MemoBinTester/workdir/mnemonica.txt').read_bytes());scope['synthetic_exact_comparisons']=count;main.save('PURHO_DICTIONARY_PROTOCOL.json',scope);print('Purho dictionary port controls passed',flush=True)

def getstatic():
 d=np.load(GEN/'purho_static.npz');return d['physical'],d['acts'],d['groups']
def synthetic(op):
 main.setup();Sol,xcore,decks=setup();c=next(c for c in main.load('generated/CONFIGS.json') if c['family']=='cyclic_gak' and c['usage']=='passphrase' and c['alphabet_name']=='EN27' and c['frame']=='c0_metadata');_,texts=main.synthetic(c,'AMBIDEXTROUSLY');key='AMBIDEXTROUSLY';e=old.Engine(config(op,27,0,'c0_metadata',key),decks,Sol,xcore)
 return {n:[0]+e.crypt([e.A.index(ch) for ch in text],False,0) for n,text in zip(['east1','west1','east2','west2','east3','west3','east4','west4','east5'],texts)}

def calibrate():
 data=getstatic();models=np.load(GEN/'ngrams.npy');keys=(GEN/'keys.txt').read_text('utf8').splitlines();flat,offsets=main.pack(keys)
 for op,f in enumerate(FAMILIES):
  name='purho_'+f;main.guard()
  if (OUT/('CALIBRATION_'+name+'.json')).exists():continue
  messages=synthetic(op);wires,lens,previous=main.openings(messages,'c0_metadata');target,valid,ok=score(np.array(list(map(ord,'AMBIDEXTROUSLY')),np.int64),op,27,0,wires,lens,previous,models,data);assert ok and valid==sum(lens);begin=time.monotonic();top,above,equal,supported,passing=screen(flat,offsets,op,27,0,wires,lens,previous,models,data,target);assert above==0 and equal>0
  rec=dict(family=name,planted_key='AMBIDEXTROUSLY',rank=above+1,higher_score_keys=above,tied_top_score_keys=equal,enumerated_dictionary_keys=len(keys),supported_keys=supported,complete_opening_keys=passing,seconds=time.monotonic()-begin,passed=True,top_keys=[dict(key=keys[i],score=s,valid_slots=v) for s,i,v in sorted(top,reverse=True)[:10]],Eye_reads=0,gate_credit=0);main.save('CALIBRATION_'+name+'.json',rec);print(json.dumps({k:v for k,v in rec.items() if k!='top_keys'}),flush=True)

def run(name):
 main.guard();proto=main.load('PURHO_DICTIONARY_PROTOCOL.json');assert proto['script_sha256']==main.sha(__import__('pathlib').Path(__file__).read_bytes());op=FAMILIES.index(name.removeprefix('purho_'));assert main.load('CALIBRATION_'+name+'.json')['passed'];data=getstatic();keys=(GEN/'keys.txt').read_text('utf8').splitlines();flat,offsets=main.pack(keys);models=np.load(GEN/'ngrams.npy');raw=(ROOT/main.old.EYE).read_bytes();assert main.sha(raw)==main.old.EYE_SHA;messages={n:v['values'] for n,v in json.loads(raw)['messages'].items()};receipts=[];tops=[]
 for m in (27,30):
  for pal in (0,1):
   for frame in ('c0_metadata','body16'):
    main.guard();id='P%02d_%d_%d_%s'%(op,m,pal,frame);path=GEN/('TOP_'+id+'.json')
    if path.exists():existing=json.loads(path.read_bytes());receipts.append(existing['receipt']);tops+=existing['top'];continue
    wires,lens,previous=main.openings(messages,frame);begin=time.monotonic();top,_,_,supported,passing=screen(flat,offsets,op,m,pal,wires,lens,previous,models,data);entries=[dict(config=id,family=name,key=keys[i],key_index=i,score=s,valid_slots=v,frame=frame,m=m,palette=pal,op=op) for s,i,v in sorted(top,reverse=True)];rec=dict(family=name,config=id,nominal_keys=len(keys),supported_keys=supported,all_openings_valid_keys=passing,seconds=time.monotonic()-begin);main.save('generated/TOP_'+id+'.json',dict(receipt=rec,top=entries));receipts.append(rec);tops+=entries;print(json.dumps(rec),flush=True)
 main.save('RESULT_'+name+'.json',dict(family=name,configurations=len(receipts),settings=receipts,nominal_key_settings=sum(x['nominal_keys'] for x in receipts),supported_key_settings=sum(x['supported_keys'] for x in receipts),all_openings_valid_keys=sum(x['all_openings_valid_keys'] for x in receipts)));main.save('generated/FAMILY_TOP_'+name+'.json',sorted(tops,key=lambda r:-r['score'])[:200])
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('mode',choices=['prepare','calibrate','run','batch']);p.add_argument('--family');a=p.parse_args()
 if a.mode=='run':run(a.family)
 elif a.mode=='batch':
  for f in FAMILIES:
   if not (OUT/('RESULT_purho_'+f+'.json')).exists():run('purho_'+f)
 else:globals()[a.mode]()
