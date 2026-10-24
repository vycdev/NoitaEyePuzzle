"""Exact cached swap-or-not actions; same old literal word/hash rule."""
import dictionary_extra_families as ex
import dictionary_key_sweep as base
from dictionary_cipher_core import njit,np,derive,find,utf8,sha256,ordchar
import heapq,time,json
@njit(cache=True)
def score(key,m,wires,lens,models):
 D0=derive(key,0);bs=utf8(key);msg=np.empty(len(bs)+3,np.int64);msg[:len(bs)]=bs;msg[len(bs)]=0
 cache=np.zeros((m+1,83),np.int64);seen=np.zeros(m+1,np.int64);scores=np.zeros(2,np.float64);valid=0
 P=np.array(list(range(65,91))+([32] if m==27 else [32,197,196,214]),np.int64)
 for j in range(9):
  D=D0.copy();a=b=30;halt=False
  for t in range(lens[j]):
   if halt:scores[0]-=20;scores[1]-=20;continue
   r=find(D,wires[j,t])
   if not 1<=r<=m:halt=True;scores[0]-=20;scores[1]-=20;continue
   c=ordchar(P[r-1]);valid+=1;scores[0]+=models[0,a,b,c];scores[1]+=models[1,a,b,c];a,b=b,c
   if not seen[r]:
    p=np.arange(83,dtype=np.int64);p[0]=r;p[r]=0;msg[len(bs)+1]=r
    for i in range(1,83):
     y=(r-i)%83
     if y<=i:continue
     msg[-1]=y;h=sha256(msg)
     if (h[0]>>24)&1:p[i]=y;p[y]=i
    cache[r]=p;seen[r]=1
   D=D[cache[r]]
 return max(scores[0],scores[1])/sum(lens),valid,True
@njit(cache=True)
def screen(flat,offsets,op,m,variant,wires,lens,previous,models,target=-1e101):
 heap=[(-1e101,-1,0)];heap.pop();above=equal=supported=passing=0
 for i in range(len(offsets)-1):
  s,v,ok=score(flat[offsets[i]:offsets[i+1]],m,wires,lens,models);supported+=1
  if s>target+1e-10:above+=1
  if abs(s-target)<=1e-10:equal+=1
  if v==sum(lens):passing+=1
  item=(s,i,v)
  if len(heap)<200:heapq.heappush(heap,item)
  elif item>heap[0]:heapq.heapreplace(heap,item)
 return heap,above,equal,supported,passing

def prepare():
 models=np.load(base.GEN/'ngrams.npy');rng=np.random.default_rng(2026102303);count=0
 for key in ('AMBIDEXTROUSLY','NOITA','ÖY','KOLMISILMÄ','A'):
  ko=np.array(list(map(ord,key)),np.int64)
  for m in (27,30):
   wires=rng.integers(0,83,(9,30),dtype=np.int64);lens=np.array([24,24,24,30,30,30,20,20,20],np.int64);prev=np.zeros(9,np.int64)
   wanted=ex.extscore(ko,14,m,0,wires,lens,prev,models);got=score(ko,m,wires,lens,models);assert wanted==got,(key,m,wanted,got);count+=1
 # Check every action entry directly against original public hash definition.
 for key in ('AMBIDEXTROUSLY','NOITA','ÖY'):
  bank=ex.defs('tier1_swap_or_not_literal.py',['should_swap','bank'])['bank'](key,30)
  ko=np.array(list(map(ord,key)),np.int64);bs=utf8(ko)
  for r in range(1,31):
   p=np.arange(83,dtype=np.int64);p[0]=r;p[r]=0
   for i in range(1,83):
    y=(r-i)%83
    if y<=i:continue
    h=sha256(np.concatenate((bs,np.array([0,r,y],np.int64))))
    if (h[0]>>24)&1:p[i]=y;p[y]=i
   assert p.tolist()==bank[r-1]
 base.save('SWAP_FAST_CONTROLS.json',dict(score_comparisons=count,exact_action_entries=3*30*83,Eye_reads=0,source_sha256=base.sha(__import__('pathlib').Path(__file__).read_bytes()),optimization='Cache each needed action per keyword across nine messages and hash each unordered swap pair once. Same literal SHA256 input and rule.'))
 print('Swap cache controls passed',flush=True)

def calibrate():
 base.setup();models=np.load(base.GEN/'ngrams.npy');keys=(base.GEN/'keys.txt').read_text('utf8').splitlines();flat,offsets=base.pack(keys);messages=ex.synthetic(14,27);wires,lens,previous=base.openings(messages,'c0_metadata');target,valid,ok=score(np.array(list(map(ord,'AMBIDEXTROUSLY')),np.int64),27,wires,lens,models);assert valid==sum(lens);begin=time.monotonic();top,above,equal,supported,passing=screen(flat,offsets,14,27,0,wires,lens,previous,models,target);assert above==0 and equal>0
 base.save('CALIBRATION_swap_or_not.json',dict(family='swap_or_not',planted_key='AMBIDEXTROUSLY',rank=above+1,higher_score_keys=above,tied_top_score_keys=equal,enumerated_dictionary_keys=len(keys),supported_keys=supported,complete_opening_keys=passing,seconds=time.monotonic()-begin,passed=True,top_keys=[dict(key=keys[i],score=s,valid_slots=v) for s,i,v in sorted(top,reverse=True)[:10]],Eye_reads=0,gate_credit=0,implementation='Exact action-cache optimization, SWAP_FAST_CONTROLS.json. First uncached full-dictionary attempt remains incomplete, not a negative result.'))
 print('Cached swap full-dictionary control rank1',flush=True)
if __name__=='__main__':
 import sys
 if sys.argv[1]=='prepare':prepare()
 elif sys.argv[1]=='calibrate':calibrate()
 else:
  assert base.load('SWAP_FAST_CONTROLS.json')['source_sha256']==base.sha(__import__('pathlib').Path(__file__).read_bytes());ex.extscreen=screen;ex.run('swap_or_not')
