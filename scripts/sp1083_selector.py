"""Frozen language-specific fourgram selection, never legality pruning."""
from sp1083_source import *
_MODELS={}
def train(kind):
 if kind in _MODELS:return _MODELS[kind]
 with numerical_slot():
  import numpy as np
  alph=ALPHABETS[kind];A=len(alph)
  if kind=='A27':paths=[G/f'books/A27_{bid}.txt'for bid in [11,84]];books=[]
  elif kind=='EN32':
   books=[fetch(bid,kind)for bid in [11,84]];paths=[ROOT/b['normalized']['path']for b in books]
  else:
   books=sources(kind,'FI29_TRAINING',count=2);paths=[ROOT/b['normalized']['path']for b in books]
  texts=[p.read_text()for p in paths];counts=collections.Counter(w for s in texts for w in s.split());pairs=collections.Counter((a,b)for s in texts for a,b in zip(s.split(),s.split()[1:]));seqs=[np.fromiter((alph.index(c)for c in s),np.int64)for s in texts];grams=[]
  for n in range(1,5):
   total=np.zeros(A**n,np.int64)
   for seq in seqs:
    ix=np.zeros(len(seq)-n+1,np.int64)
    for j in range(n):ix=ix*A+seq[j:j+len(ix)]
    total+=np.bincount(ix,minlength=A**n)
   grams.append(total.reshape((A,)*n))
  prob=(grams[0]+.1)/(grams[0].sum()+.1*A)
  for n in range(2,5):prob=(grams[n-1]+10*np.expand_dims(prob,0))/(grams[n-1].sum(axis=-1,keepdims=True)+10)
  lp=np.ascontiguousarray(np.log(prob).ravel());p=G/f'selector_{kind}.npy';np.save(p,lp)
  if kind=='A27':assert sha(p)=='2b01ef8ccd90d54b41737d4b5e94c131a96f4bbf3891c130585f759277546fd3'
  m=dict(lp=lp,counts=counts,pairs=pairs,total=sum(counts.values()),V=len(counts));_MODELS[kind]=m
  write(R/f'SELECTOR_{kind}_FREEZE1083.json',dict(before_any_fresh_plant=True,kind=kind,alphabet=alph,training_books=books,training_files=[pin(p)for p in paths],table=pin(p),equations='A27v3 interpolated fourgram scalar equations: unigrams+.1; suffix backoff concentration10 at orders2..4. Max full-body4gram sum; tie(q,naming,text,c). FI29 uses only its disjoint public Finnish training prose. EN32 uses PG11/84 with five frozen punctuation marks.',gate_grade='Amended owner rule: >=98%, all differences certified by legal exact full replay; unique plaintext exact. No English score or threshold grades Finnish. Null silence means zero legal classes.'))
  return m
def score(w,kind):
 lp=train(kind)['lp'];A=len(ALPHABETS[kind]);return math.fsum(float(lp[((a*A+b)*A+c)*A+d])for r in w['text']for a,b,c,d in zip(r,r[1:],r[2:],r[3:]))
def select(obj,kind):
 if not obj['witnesses']:return None,None
 ss=[(score(w,kind),w)for w in obj['witnesses']];s,w=min(ss,key=lambda x:(-x[0],x[1]['key'],x[1]['naming'],x[1]['text'],x[1].get('c',[])));return w,s
def review(w,kind):
 m=train(kind);alph=ALPHABETS[kind];text=[''.join(alph[a]for a in r)for r in w['text']];words=[z for r in text for z in re.findall('[a-zäö]+',r)];return dict(text=text,language_selector_score=score(w,kind),word_review=dict(words=len(words),known_training_words=sum(z in m['counts']for z in words),oov_characters=sum(len(z)for z in words if z not in m['counts'])),v3_scope='Exact A27v3 selection equations generalized to frozen alphabet and language-specific training; no transferred English readability cut for Finnish/punctuation.')
def main():
 clock('selector_freeze_before')
 for k in ALPHABETS:train(k)
 write(R/'WIDE_ALPHABETS_FREEZE1083.json',dict(before_any_fresh_plant=True,alphabets={k:ALPHABETS[k]for k in ['FI29','EN32']},tables=['CYL7','MATRIX9','P'],P_widths=list(range(5,13)),h_tables='Fixed1079/1081h(s), including modulo27. Only available rank steps widen to1..29/32. All83resets/free83!namings; full plaintext-class deduplication.',source='SOURCE_JOIN_FREEZE1079 with the frozen alphabet normalization; FI29 preservesäö and foldsåtoa; EN32 retains .,;:? and maps other separators toSPACE. New disjoint public books percohort.',owner_rule=read(R/'PINS1083.json')['owner_rule'],cohorts='4sealed pilot plants+8synthetic blocknulls; pilot>=3/4ownerpasses and allsilent/complete =>4freshgate+4nulls. Passedgate=>4Eye-parentnulls then1parentcensus. A cappedcallisUNRESOLVED.',cap_seconds=300,storage_classes=65536,shared_blocking_slots=2,seeds='1083400000+100000*combo_index+10000*gateflag+i; naming+3000,null+1000*(j+1); Eye1083980000+100*combo_index+i',skip='Do not start a new combination after9900awake seconds(2:45).'))
 clock('selector_and_wide_freeze_complete');checkpoint('freeze FI29andEN32 alphabets and separate language selectors')
if __name__=='__main__':main()
