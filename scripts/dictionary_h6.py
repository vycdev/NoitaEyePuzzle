"""Exact old H6 four-residue keyword rule with its unchanged public syllables."""
import json,time,heapq,random
import dictionary_key_sweep as base
import dictionary_extra_families as extra
from dictionary_cipher_core import njit,np
CAP=128
TABLE=base.ROOT/'results/tier1_h6_syllable_preflight_20261010/generated/finnish_syllables.json'
def units():
 raw=TABLE.read_bytes();assert base.sha(raw)=='c94c935e43cb89e168616211db9216c3986158ed1bf3e979527f21e74820c571';return json.loads(raw)['top83']
def arrays():
 u=units();offset=np.zeros(84,np.int64);flat=[]
 for i,s in enumerate(u):flat += [base.CHARS.index(c) for c in s.upper()];offset[i+1]=len(flat)
 return np.array(flat,np.int64),offset
@njit(cache=True)
def key4(word):
 k=np.zeros(4,np.int64)
 for i,c in enumerate(word):k[i%4]=(k[i%4]+c)%83
 return k
@njit(cache=True)
def pathscore(cipher,k,mask,positions,flat,offset,models,language):
 a=b=30;last=0;score=0.;count=0
 for t,c in enumerate(cipher):
  j=positions[t];epsilon=(mask>>j)&1 if j>=0 else 0;p=(c-epsilon-last-k[t%4])%83;last=p
  for z in range(offset[p],offset[p+1]):
   value=flat[z];score+=models[language,a,b,value];count+=1;a,b=b,value
 return score/max(1,count)
@njit(cache=True)
def score(word,wires,lens,positions,pathcounts,flat,offset,models):
 k=key4(word);scores=np.zeros(2,np.float64)
 for i in range(9):
  if pathcounts[i]>128:return -1e100,False
  for language in range(2):
   best=-1e100
   for mask in range(pathcounts[i]):best=max(best,pathscore(wires[i,:lens[i]],k,mask,positions[i],flat,offset,models,language))
   scores[language]+=best
 return max(scores[0],scores[1])/9,True
@njit(cache=True)
def screen(words,offs,wires,lens,positions,pathcounts,flat,offset,models,target=-1e101):
 heap=[(-1e101,-1)];heap.pop();above=equal=supported=0
 for i in range(len(offs)-1):
  s,ok=score(words[offs[i]:offs[i+1]],wires,lens,positions,pathcounts,flat,offset,models)
  if not ok:continue
  supported+=1
  if s>target+1e-10:above+=1
  if abs(s-target)<=1e-10:equal+=1
  item=(s,i)
  if len(heap)<200:heapq.heappush(heap,item)
  elif item>heap[0]:heapq.heapreplace(heap,item)
 return heap,above,equal,supported

def old():return extra.defs('tier1_h6_literal_syllables.py',['key4','encode','inverses'],{'CAP':CAP})
def packet(messages):
 names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];lengths=[25,25,25,31,31,31,21,21,21];rows=[messages[n][:length] for n,length in zip(names,lengths)];lens=np.array(list(map(len,rows)),np.int64);wire=np.zeros((9,max(lens)),np.int64);positions=np.full(wire.shape,-1,np.int64);counts=[]
 for i,c in enumerate(rows):
  wire[i,:len(c)]=c;j=0
  for t in range(1,len(c)):
   if c[t]==(c[t-1]+1)%83:positions[i,t]=j;j+=1
  counts.append(1<<j)
 return wire,lens,positions,np.array(counts,np.int64)

def prepare():
 table=units();h=old();rng=random.Random(2026102306);checks=0
 for word in ('AMBIDEXTROUSLY','NOITA','KOLMISILMÄ','BLACK_HOLE'):
  k=h['key4'](word);assert key4(np.array(list(map(ord,word)),np.int64)).tolist()==k
  for _ in range(20):
   p=[rng.randrange(83) for i in range(60)];c=h['encode'](p,k);paths=h['inverses'](c,k,cap=None);assert p in [r['plain'] for r in paths['paths']]
   flat,offset=arrays();models=np.load(base.GEN/'ngrams.npy');positions=np.full(len(c),-1,np.int64)
   for j,t in enumerate(paths['opportunities']):positions[t]=j
   for r in paths['paths']:
    text=''.join(table[x] for x in r['plain']).upper();a=b=30;s=0.
    for ch in text:value=base.CHARS.index(ch);s+=models[1,a,b,value];a,b=b,value
    observed=pathscore(np.array(c,np.int64),np.array(k,np.int64),r['mask'],positions,flat,offset,models,1);assert abs(observed-s/len(text))<1e-10
   checks+=1
 base.save('H6_PROTOCOL.json',dict(source='scripts/tier1_h6_literal_syllables.py',source_sha256=base.sha((base.ROOT/'scripts/tier1_h6_literal_syllables.py').read_bytes()),port_sha256=base.sha(__import__('pathlib').Path(__file__).read_bytes()),table_path=str(TABLE.relative_to(base.ROOT)),table_sha256=base.sha(TABLE.read_bytes()),units=83,underlying_letters=''.join(sorted(set(''.join(table)))),underlying_letter_count=len(set(''.join(table))),key_derivation='Existing k[j]=sum(ord(normalized word[i]) for i%4=j) mod83; same p[-1]=0, phase0, full c0 text, equality bump and all inverse branches.',frames=['full_only'],opening_rule='Decode c0 as needed for recurrence plus24/20/30 post-marker symbols, preserving the old header carry. No new alphabet, spacing, phase or key family.',score='Fixed character trigram model, native syllables uppercased for scoring only. For each language and message take best mean character score over ALL inverse paths; mean nine messages, then max language. No word-boundary inference. Full reading retains all paths and displays the best full path per message for the same winning language.',cap=128,source_comparisons=checks,validity='Every syllable ID0..82 is valid by construction; alphabet validity is not a signal. No retired83-character catalog is read.',Eye_reads=0))
 print('H6 source/inverse controls passed',flush=True)

def synthetic():
 u=units();encode=old()['encode'];k=old()['key4']('AMBIDEXTROUSLY')
 first=['se','on','pi','e','ni','ta','ri','na','ja','mi','nä','o','len','se','jo','ka','on','nyt','ko','to','na','ja','se','on']
 six=['se','on','tä','mä','ja'];four=six+['hän','on','nyt','ko'];trio=four+['va','mi','nä','o','len','se','jo','ka','on','nyt','ko']
 assert len(first)==24 and len(trio)==20
 prefixes=[first+tail for tail in (['ta','ri','na'],['niin'],['tä','mä'])]+[six+['mi','nä'],four+['to','na'],six+['si','nä']]+[trio+tail for tail in (['to','na'],['va'],['ta'])]
 tail=['tä','mä','on','pi','e','ni','ta','ri','na','si','nä','o','le','t','sa','ma','kuin','mi','nä','hän','on','nyt','ko','to','na','se','on','niin']
 lengths=[99,103,118,102,137,124,119,120,114];messages={}
 for name,prefix,length in zip(['east1','west1','east2','west2','east3','west3','east4','west4','east5'],prefixes,lengths):
  p=['ja']+prefix
  while len(p)<length:p+=tail
  p=p[:length];ids=[u.index(s) for s in p];messages[name]=encode(ids,k)
 for a,b,depth in [('east1','west1',24),('east1','east2',24),('east4','west4',20),('east4','east5',20),('west2','east3',5),('east3','east4',9),('east1','east4',2)]:
  x=messages[a][1:];y=messages[b][1:];assert next(i for i,(v,w) in enumerate(zip(x,y)) if v!=w)==depth
 return messages

def keys():return (base.GEN/'keys.txt').read_text('utf8').splitlines()+(base.GEN/'noita_keys.txt').read_text('utf8').splitlines()
def calibrate():
 words=keys();wf,wo=base.pack(words);wires,lens,positions,counts=packet(synthetic());flat,offset=arrays();models=np.load(base.GEN/'ngrams.npy');target,ok=score(np.array(list(map(ord,'AMBIDEXTROUSLY')),np.int64),wires,lens,positions,counts,flat,offset,models);assert ok;begin=time.monotonic();top,above,equal,supported=screen(wf,wo,wires,lens,positions,counts,flat,offset,models,target);record=dict(family='h6_syllables',planted_key='AMBIDEXTROUSLY',rank=above+1,higher_score_keys=above,tied_top_score_keys=equal,enumerated_dictionary_keys=len(words),supported_keys=supported,seconds=time.monotonic()-begin,passed=above==0 and equal>0,top_keys=[dict(key=words[i],score=s) for s,i in sorted(top,reverse=True)[:10]],Eye_reads=0,gate_credit=0);base.save('CALIBRATION_h6_syllables.json',record);print(json.dumps(record),flush=True)
def run():
 base.guard();assert base.load('CALIBRATION_h6_syllables.json')['passed'],'Do not release failed calibration';assert base.load('H6_PROTOCOL.json')['port_sha256']==base.sha(__import__('pathlib').Path(__file__).read_bytes());words=keys();wf,wo=base.pack(words);raw=(base.ROOT/base.old.EYE).read_bytes();assert base.sha(raw)==base.old.EYE_SHA;messages={n:v['values'] for n,v in json.loads(raw)['messages'].items()};wires,lens,positions,counts=packet(messages);flat,offset=arrays();models=np.load(base.GEN/'ngrams.npy');begin=time.monotonic();top,_,_,supported=screen(wf,wo,wires,lens,positions,counts,flat,offset,models);entries=[dict(config='H6_full',family='h6_syllables',key=words[i],key_index=i,score=s,frame='full') for s,i in sorted(top,reverse=True)];receipt=dict(config='H6_full',family='h6_syllables',nominal_keys=len(words),supported_keys=supported,all_openings_valid_keys=supported,validity_is_automatic=True,seconds=time.monotonic()-begin,opening_inverse_path_counts=counts.tolist());base.save('generated/TOP_H6_full.json',dict(receipt=receipt,top=entries));base.save('RESULT_h6_syllables.json',dict(family='h6_syllables',configurations=1,settings=[receipt],nominal_key_settings=len(words),supported_key_settings=supported,all_openings_valid_keys=supported,validity_is_automatic=True));base.save('generated/FAMILY_TOP_h6_syllables.json',entries);print(json.dumps(receipt),flush=True)
if __name__=='__main__':
 import sys
 globals()[sys.argv[1]]()
