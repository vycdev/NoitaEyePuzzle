"""Exact faster scoring for fixed inverse and named shuffle ports; no model change."""
import dictionary_key_sweep as base
from dictionary_cipher_core import njit,np,derive,find,alphabet,alphakey,shuffle_power
import dictionary_cipher_core as core
import heapq,json,time
INV=np.array([0]+[pow(i,-1,83) for i in range(1,83)],np.int64)
@njit(cache=True)
def powerfast(kind,e):
 p=shuffle_power(kind,1);out=np.arange(83,dtype=np.int64)
 while e:
  if e&1:out=out[p]
  p=p[p];e//=2
 return out
@njit(cache=True)
def specialscore(key,cfg,wires,lens,previous,models):
 op,dm,pal,x,y,z,m,usage=cfg;k=alphakey(key) if usage==1 else key;A=alphabet(m,key,usage)
 if op in (9,10,11) or(op==8 and x==0):
  for c in k:
   if c<65 or c>90:return -1e100,0,False
 D0=derive(k,dm);rankmap=np.full(83,-1,np.int64)
 for j in range(m):rankmap[1+j if pal==0 else 1+81*j//(m-1)]=j
 scores=np.zeros(2,np.float64);valid=0
 cache=np.zeros((27,83),np.int64);seen=np.zeros(27,np.int64)
 prepared=None
 if op==8:
  # Columnar setup avoids the slower named powers; replace only those powers.
  temp=cfg.copy();temp[3]=1;prepared=core.initialize(key,temp,max(lens))
  if x==0:
   bank=prepared[15];head=alphakey(key)[:10];red=head[3:];sums=np.zeros(3,np.int64)
   for c in np.array(list(range(65,91))+list(range(48,58))+[32,197,196,214],np.int64):
    g=0 if find(red,c)>=0 else 1 if 65<=c<=81 and not(z==1 and c==81) else 2;sums[g]+=c
   for g in range(3):bank[g]=np.roll(powerfast(g,1+(sum(k)-64*len(k)+sums[g])%82),-g-1)
 if op in (9,10,11) and x==1:cache[0]=powerfast(op-9,sum(k)-64*len(k));seen[0]=1
 for i in range(9):
  a=b=30;D=D0.copy();stopped=False
  if op==8:
   tokens,ok=core.crypt_state(wires[i,:lens[i]],previous[i],cfg,prepared,True,True)
  else:tokens=np.full(lens[i],-1,np.int64)
  for t in range(lens[i]):
   if op!=8 and not stopped:
    r=find(D,wires[i,t]);token=rankmap[r];tokens[t]=token
    if token<0:stopped=True
    elif op==12:
     nxt=D.copy()
     for j in range(83):nxt[j]=D[(r+INV[j])%83]
     D=nxt
    else:
     at=0 if x==1 else k[t%len(k)]-64
     if not seen[at]:cache[at]=powerfast(op-9,at);seen[at]=1
     D[0],D[r]=D[r],D[0];D=D[cache[at]]
   token=tokens[t]
   if token<0:scores[0]-=20;scores[1]-=20;a=b=30
   else:
    c=A[token];valid+=1;scores[0]+=models[0,a,b,c];scores[1]+=models[1,a,b,c];a,b=b,c
 return max(scores[0],scores[1])/sum(lens),valid,True
@njit(cache=True)
def score(key,cfg,wires,lens,previous,models):
 if cfg[0] in (8,9,10,11,12):return specialscore(key,cfg,wires,lens,previous,models)
 return base.score_one(key,cfg,wires,lens,previous,models)
@njit(cache=True)
def screen(flat,offsets,cfg,wires,lens,previous,models,target_score=-1e101):
 heap=[(-1e101,-1,0)];heap.pop();above=equal=supported=passing=0
 for i in range(len(offsets)-1):
  s,v,ok=score(flat[offsets[i]:offsets[i+1]],cfg,wires,lens,previous,models)
  if not ok:continue
  supported+=1
  if s>target_score+1e-10:above+=1
  if abs(s-target_score)<=1e-10:equal+=1
  if v==sum(lens):passing+=1
  item=(s,i,v)
  if len(heap)<200:heapq.heappush(heap,item)
  elif item>heap[0]:heapq.heapreplace(heap,item)
 return heap,above,equal,supported,passing

def prepare():
 base.setup();models=np.load(base.GEN/'ngrams.npy');rows=base.load('generated/CONFIGS.json');rng=np.random.default_rng(2026102302);count=0
 keys=['AMBIDEXTROUSLY','NOITA','KOLMISILMÄ','A','ÖY','KIRJA','MAGICK']
 for c in rows:
  if c['vector'][0] not in (8,9,10,11,12):continue
  cfg=np.array(c['vector'],np.int64)
  for word in keys:
   k=np.array(list(map(ord,word)),np.int64);wires=rng.integers(0,83,(9,30),dtype=np.int64);lens=np.array([24,24,24,30,30,30,20,20,20],np.int64);previous=rng.integers(0,83,9,dtype=np.int64)
   expected=base.score_one(k,cfg,wires,lens,previous,models);observed=score(k,cfg,wires,lens,previous,models);assert expected==observed,(c,word,expected,observed);count+=1
 base.save('FAST_CONTROLS.json',dict(exact_score_and_validity_comparisons=count,seed=2026102302,keys=keys,scope='All affected1104-menu variants, alphabets/usages/frames, random invalid inputs, source-preserving binary permutation powers and constant modular inverses. No Eye inputs.',Eye_reads=0,script_sha256=base.sha(__import__('pathlib').Path(__file__).read_bytes())))
 flat,offsets=base.pack((base.GEN/'keys.txt').read_text('utf8').splitlines())
 for family in ('class_xgak','faro_out_hold','faro_in_hold','gilbreath_hold','inverse_pull'):
  base.guard();c=next(c for c in rows if c['family']==family and c['usage']=='passphrase' and c['alphabet_name']=='EN27' and c['frame']=='c0_metadata');messages,texts=base.synthetic(c,'AMBIDEXTROUSLY');wire,lens,previous=base.openings(messages,'c0_metadata');cfg=np.array(c['vector'],np.int64);target,valid,ok=score(np.array(list(map(ord,'AMBIDEXTROUSLY')),np.int64),cfg,wire,lens,previous,models);begin=time.monotonic();_,above,equal,supported,passing=screen(flat,offsets,cfg,wire,lens,previous,models,target);assert above==0 and equal==1
  base.save('FAST_CALIBRATION_'+family+'.json',dict(family=family,rank=above+1,tied_top_score_keys=equal,enumerated_dictionary_keys=len(offsets)-1,supported_keys=supported,complete_opening_keys=passing,seconds=time.monotonic()-begin,passed=True,Eye_reads=0));print(family,'fast full-dictionary control rank1',flush=True)
if __name__=='__main__':prepare()
