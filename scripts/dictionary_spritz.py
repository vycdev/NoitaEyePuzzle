"""Existing literal Spritz83 feedback rule with declared observed/zero reset frames."""
import json,time,heapq,math
import dictionary_key_sweep as base
import dictionary_extra_families as extra
from dictionary_cipher_core import njit,np,ordchar
@njit(cache=True)
def update(s,v):
 v[0]=(v[0]+v[4])%83;v[1]=(v[2]+s[(v[1]+s[v[0]])%83])%83;v[2]=(v[0]+v[2]+s[v[1]])%83;s[v[0]],s[v[1]]=s[v[1]],s[v[0]]
@njit(cache=True)
def shuffle(s,v):
 for q in range(3):
  for _ in range(166):update(s,v)
  v[4]=(v[4]+1)%83
  if v[4]==0:v[4]=1
  if q<2:
   for i in range(41):
    j=82-i
    if s[i]>s[j]:s[i],s[j]=s[j],s[i]
 v[5]=0
@njit(cache=True)
def nibble(s,v,x):
 if v[5]==41:shuffle(s,v)
 q=41+x;a=v[5];s[a],s[q]=s[q],s[a];v[5]+=1
@njit(cache=True)
def absorb(s,v,b):nibble(s,v,b%10);nibble(s,v,b//10)
@njit(cache=True)
def setup(key):
 s=np.arange(83,dtype=np.int64);v=np.array([0,0,0,0,1,0],np.int64)
 for c in key:absorb(s,v,c%83)
 if v[5]==41:shuffle(s,v)
 v[5]+=1
 return s,v
@njit(cache=True)
def drip(s,v):
 if v[5]:shuffle(s,v)
 update(s,v);v[3]=s[(v[1]+s[(v[0]+s[(v[3]+v[2])%83])%83])%83];return v[3]
@njit(cache=True)
def crypt(data,h,key,m,decrypt=True):
 s,v=setup(key);out=np.full(len(data),-1,np.int64)
 for t,x in enumerate(data):
  z=drip(s,v)%82
  if decrypt:
   d=(x-h)%83
   if not d:break
   p=(d-1-z)%82
   if p>=m:break
   out[t]=p;h=x
  else:p=x;h=(h+1+(p+z)%82)%83;out[t]=h
  absorb(s,v,p)
 return out
@njit(cache=True)
def score(key,m,wires,lens,previous,models):
 init_s,init_v=setup(key);first=drip(init_s,init_v)%82;scores=np.zeros(2,np.float64);valid=0
 A=np.array(list(range(26))+([29] if m==27 else [26,27,28,29]),np.int64)
 for j in range(9):
  s=init_s.copy();v=init_v.copy();h=previous[j];a=b=30;halt=False
  for t in range(lens[j]):
   if halt:scores[0]-=20;scores[1]-=20;continue
   z=first if t==0 else drip(s,v)%82;d=(wires[j,t]-h)%83
   p=(d-1-z)%82 if d else -1
   if not 0<=p<m:halt=True;scores[0]-=20;scores[1]-=20;continue
   c=A[p];valid+=1;scores[0]+=models[0,a,b,c];scores[1]+=models[1,a,b,c];a,b=b,c;absorb(s,v,p);h=wires[j,t]
 return max(scores[0],scores[1])/sum(lens),valid,True
@njit(cache=True)
def screen(flat,offsets,m,wires,lens,previous,models,target=-1e101):
 heap=[(-1e101,-1,0)];heap.pop();above=equal=supported=passing=0
 for i in range(len(offsets)-1):
  s,v,_=score(flat[offsets[i]:offsets[i+1]],m,wires,lens,previous,models);supported+=1
  if s>target+1e-10:above+=1
  if abs(s-target)<=1e-10:equal+=1
  if v==sum(lens):passing+=1
  item=(s,i,v)
  if len(heap)<200:heapq.heappush(heap,item)
  elif item>heap[0]:heapq.heapreplace(heap,item)
 return heap,above,equal,supported,passing

def helpers():
 return extra.defs('tier1_spritz_feedback.py',['Spritz','setup','encode_ids','decode'],{'isqrt':math.isqrt,'gcd':math.gcd})
def packet(messages,frame):
 wires,lens,previous=base.openings(messages,'body16' if frame=='body16' else 'c0_metadata')
 if frame=='common_zero':previous=np.zeros(9,np.int64)
 return wires,lens,previous

def prepare():
 h=helpers();count=0
 for word in ('AMBIDEXTROUSLY','NOITA','KOLMISILMÄ','BLACK_HOLE','FIREBALL2'):
  key=np.array(list(map(ord,word)),np.int64)
  for m in (27,30):
   A=base.ALP['EN27' if m==27 else 'FI30'];text=A+A[:5];tokens=np.array([A.index(c) for c in text],np.int64)
   for previous in (0,37):
    expected=h['encode_ids'](tokens.tolist(),h['setup'](word),previous)[0];got=crypt(tokens,previous,key,m,False);assert got.tolist()==expected;decoded=crypt(got,previous,key,m);assert decoded.tolist()==tokens.tolist();assert h['decode'](expected,A,word,previous)[0]==text;count+=1
 base.save('SPRITZ_PROTOCOL.json',dict(source='scripts/tier1_spritz_feedback.py',source_sha256=base.sha((base.ROOT/'scripts/tier1_spritz_feedback.py').read_bytes()),port_sha256=base.sha(__import__('pathlib').Path(__file__).read_bytes()),exact_source_comparisons=count,frames={'common_zero':'Remove c0; common literal outer h=0; fresh Spritz word state before c1.','c0_metadata':'Remove c0; observed c0 supplies h; fresh word state before c1.','body16':'Fresh word state before c16; observed c15 supplies h.'},key_derivation='NFC uppercase key, absorb each Unicode ordinal mod83, stop; same existing83 Spritz and plaintext feedback/nonzero gap82 rule. No unknown primer fit. Historical first-letter-derived common h menu is not reopened.',alphabets=base.ALP,Eye_reads=0));print('Spritz source controls passed',flush=True)

def keys():return (base.GEN/'keys.txt').read_text('utf8').splitlines()+(base.GEN/'noita_keys.txt').read_text('utf8').splitlines()
def calibrate():
 base.setup();h=helpers();c=next(c for c in base.load('generated/CONFIGS.json') if c['family']=='cyclic_gak' and c['usage']=='passphrase' and c['alphabet_name']=='EN27' and c['frame']=='c0_metadata');_,texts=base.synthetic(c,'AMBIDEXTROUSLY');A=base.ALP['EN27'];messages={n:[0]+h['encode_ids']([A.index(x) for x in text],h['setup']('AMBIDEXTROUSLY'),0)[0] for n,text in zip(['east1','west1','east2','west2','east3','west3','east4','west4','east5'],texts)};wires,lens,previous=packet(messages,'common_zero');words=keys();flat,offsets=base.pack(words);models=np.load(base.GEN/'ngrams.npy');target,valid,_=score(np.array(list(map(ord,'AMBIDEXTROUSLY')),np.int64),27,wires,lens,previous,models);assert valid==sum(lens);begin=time.monotonic();_,above,equal,supported,passing=screen(flat,offsets,27,wires,lens,previous,models,target);assert above==0 and equal>0
 base.save('CALIBRATION_spritz_feedback.json',dict(family='spritz_feedback',planted_key='AMBIDEXTROUSLY',rank=above+1,tied_top_score_keys=equal,higher_score_keys=above,enumerated_dictionary_keys=len(words),supported_keys=supported,complete_opening_keys=passing,seconds=time.monotonic()-begin,passed=True,Eye_reads=0,gate_credit=0));print('Spritz full-dictionary control rank1',flush=True)
def run():
 assert base.load('CALIBRATION_spritz_feedback.json')['passed'];assert base.load('SPRITZ_PROTOCOL.json')['port_sha256']==base.sha(__import__('pathlib').Path(__file__).read_bytes());words=keys();flat,offsets=base.pack(words);models=np.load(base.GEN/'ngrams.npy');raw=(base.ROOT/base.old.EYE).read_bytes();assert base.sha(raw)==base.old.EYE_SHA;messages={n:v['values'] for n,v in json.loads(raw)['messages'].items()};receipts=[];tops=[]
 for m in (27,30):
  for frame in ('common_zero','c0_metadata','body16'):
   base.guard();id='S%d_%s'%(m,frame);path=base.GEN/('TOP_'+id+'.json')
   if path.exists():e=json.loads(path.read_bytes());receipts.append(e['receipt']);tops+=e['top'];continue
   wires,lens,previous=packet(messages,frame);begin=time.monotonic();top,_,_,supported,passing=screen(flat,offsets,m,wires,lens,previous,models);entries=[dict(config=id,family='spritz_feedback',key=words[i],key_index=i,score=s,valid_slots=v,frame=frame,m=m) for s,i,v in sorted(top,reverse=True)];r=dict(config=id,family='spritz_feedback',nominal_keys=len(words),supported_keys=supported,all_openings_valid_keys=passing,seconds=time.monotonic()-begin);base.save('generated/TOP_'+id+'.json',dict(receipt=r,top=entries));receipts.append(r);tops+=entries;print(json.dumps(r),flush=True)
 base.save('RESULT_spritz_feedback.json',dict(family='spritz_feedback',configurations=len(receipts),settings=receipts,nominal_key_settings=sum(x['nominal_keys'] for x in receipts),supported_key_settings=sum(x['supported_keys'] for x in receipts),all_openings_valid_keys=sum(x['all_openings_valid_keys'] for x in receipts)));base.save('generated/FAMILY_TOP_spritz_feedback.json',sorted(tops,key=lambda r:-r['score'])[:200])
if __name__=='__main__':
 import sys
 globals()[sys.argv[1]]()
