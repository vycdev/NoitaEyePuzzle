"""Optional exact two-word enumeration for the existing numeric cyclic rule."""
import json,time,heapq
import dictionary_key_sweep as base
from dictionary_cipher_core import njit,np,derive
@njit(cache=True)
def pairscore(key,wires,lens,previous,models):
 D=derive(key,0);inv=np.empty(83,np.int64)
 for i in range(83):inv[D[i]]=i
 scores=np.zeros(2,np.float64);valid=0
 for i in range(9):
  prev=inv[previous[i]];a=b=30;halt=False
  for t in range(lens[i]):
   if halt:scores[0]-=20;scores[1]-=20;continue
   now=inv[wires[i,t]];r=(now-prev)%83;prev=now
   if not 1<=r<=30:halt=True;scores[0]-=20;scores[1]-=20;continue
   c=r-1;valid+=1;scores[0]+=models[0,a,b,c];scores[1]+=models[1,a,b,c];a,b=b,c
 return max(scores[0],scores[1])/sum(lens),valid
@njit(cache=True)
def block(flat,offsets,first,last,wires,lens,previous,models,target=-1e101):
 heap=[(-1e101,-1,-1,0)];heap.pop();above=equal=passing=0
 for a in range(first,last):
  one=flat[offsets[a]:offsets[a+1]]
  for b in range(len(offsets)-1):
   two=flat[offsets[b]:offsets[b+1]];key=np.concatenate((one,two));score,valid=pairscore(key,wires,lens,previous,models)
   if score>target+1e-10:above+=1
   if abs(score-target)<=1e-10:equal+=1
   if valid==sum(lens):passing+=1
   item=(score,a,b,valid)
   if len(heap)<200:heapq.heappush(heap,item)
   elif item>heap[0]:heapq.heapreplace(heap,item)
 return heap,above,equal,passing

def run(calibration):
 base.setup();models=np.load(base.GEN/'ngrams.npy');lists={lang:json.loads((base.GEN/('frequent_'+lang+'.json')).read_bytes()) for lang in ('en','fi')}
 c=next(c for c in base.load('generated/CONFIGS.json') if c['family']=='cyclic_gak' and c['usage']=='passphrase' and c['alphabet_name']=='FI30' and c['frame']=='c0_metadata' and c['variant']==dict(deck='numericmix',palette='dense',sign=1))
 if calibration:
  assert 'KNOWLEDGE' in lists['en'] and 'TRUTH' in lists['en'];messages,texts=base.synthetic(c,'KNOWLEDGETRUTH');frames=['c0_metadata']
 else:
  assert base.load('PAIR_CALIBRATION.json')['passed'];raw=(base.ROOT/base.old.EYE).read_bytes();assert base.sha(raw)==base.old.EYE_SHA;messages={n:v['values'] for n,v in json.loads(raw)['messages'].items()};frames=['c0_metadata','body16']
 reports=[];alltop=[]
 for frame in frames:
  wires,lens,previous=base.openings(messages,frame);target,valid=pairscore(np.array(list(map(ord,'KNOWLEDGETRUTH')),np.int64),wires,lens,previous,models) if calibration else (-1e101,0)
  above=equal=passing=trials=0;top=[];begin=time.monotonic()
  for lang,keys in lists.items():
   flat,offsets=base.pack(keys)
   for first in range(0,5000,100):
    base.guard();last=min(first+100,5000);t=time.monotonic();picked,a,e,p=block(flat,offsets,first,last,wires,lens,previous,models,target);above+=a;equal+=e;passing+=p;trials+=(last-first)*5000
    top += [dict(config='PAIR_'+frame,family='two_word_cyclic',key=keys[i]+keys[j],word1=keys[i],word2=keys[j],language_list=lang,score=s,valid_slots=v,frame=frame) for s,i,j,v in picked];top=sorted(top,key=lambda r:-r['score'])[:200]
    if first%1000==0:print(json.dumps(dict(calibration=calibration,frame=frame,lang=lang,first=first,trials=trials,seconds=time.monotonic()-begin)),flush=True)
  rec=dict(frame=frame,family='two_word_cyclic',nominal_keys=trials,supported_keys=trials,all_openings_valid_keys=passing,seconds=time.monotonic()-begin,rank=above+1,higher_score_pairs=above,tied_top_score_pairs=equal)
  reports.append(rec);alltop+=top
  if calibration:
   assert above==0 and equal>0
   base.save('PAIR_CALIBRATION.json',dict(passed=True,planted_key='KNOWLEDGETRUTH',**rec,Eye_reads=0,gate_credit=0))
  else:base.save('generated/TOP_PAIR_'+frame+'.json',dict(receipt=rec,top=top))
 if not calibration:
  base.save('RESULT_two_word_cyclic.json',dict(family='two_word_cyclic',configurations=len(reports),settings=reports,nominal_key_settings=sum(r['nominal_keys'] for r in reports),supported_key_settings=sum(r['supported_keys'] for r in reports),all_openings_valid_keys=sum(r['all_openings_valid_keys'] for r in reports)))
  base.save('generated/FAMILY_TOP_two_word_cyclic.json',sorted(alltop,key=lambda r:-r['score'])[:200])

if __name__=='__main__':
 import sys
 base.save('PAIR_PROTOCOL.json',dict(family='Existing cyclic_gak only; numericmix positive dense FI30, passphrase, two declared frames',key_menu='Every ordered pair in5000x5000 wordfreq English and Finnish independently, concatenate unchanged uppercase words with no separator.50,000,000 nominal pairs; aliases/duplicate concatenations not counted as distinct keys.',word_lists={lang:dict(path='generated/frequent_'+lang+'.json',sha256=base.sha((base.GEN/('frequent_'+lang+'.json')).read_bytes()),count=5000) for lang in ('en','fi')},score='Exact base first-invalid trigram score. One full50million-pair synthetic rank control before real pair trials.',source_sha256=base.sha(__import__('pathlib').Path(__file__).read_bytes())))
 run(sys.argv[1]=='calibrate')
