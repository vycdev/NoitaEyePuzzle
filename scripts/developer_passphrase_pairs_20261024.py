"""Explicit two-input interpretations of the two developer phrase pairs.
Only existing core transitions are used. Derivations and domains are declared;
this is a finite literal menu, not an unknown-key search.
"""
import argparse,collections,itertools,json,time
import developer_passphrases_20261024 as t
np,base=t.setup()
import dictionary_extra_families as ex
ALP=t.ALP;GEN=t.GEN

def pairs():
 records=[]
 for ai,bi in [(0,1),(1,0),(2,3),(3,2)]:
  a,b=t.PHRASES[ai],t.PHRASES[bi]
  forms=[('as_written',a,b),('uppercase',a.upper(),b.upper()),('lowercase',a.lower(),b.lower()),('words_spaced',' '.join(t.camel(a)),' '.join(t.camel(b))),('words_spaced_upper',' '.join(t.camel(a)).upper(),' '.join(t.camel(b)).upper()),('words_spaced_lower',' '.join(t.camel(a)).lower(),' '.join(t.camel(b)).lower()),('first16',a[:16],b[:16]),('first16_upper',a[:16].upper(),b[:16].upper()),('first16_lower',a[:16].lower(),b[:16].lower())]
  for label,key,iv in forms:records.append(dict(id='P%03d'%(len(records)+1),key=key,iv=iv,variant=label,phrase_indices=[ai,bi]))
 return records

def jobs():
 out=[]
 for family in ['chaocipher_two_discs','xgak_deck_action','plaintext_autokey_primer','gromark_primer','lc4_nonce','chameleon_iv']:
  if family=='chaocipher_two_discs':menu=itertools.product(ALP,(0,1),(0,1),(0,1),(41,42),(0,1))
  elif family=='xgak_deck_action':menu=itertools.product(ALP,(0,1),(0,1),(0,1),(0,),(0,1))
  elif family=='plaintext_autokey_primer':menu=itertools.product(ALP,(0,1),(0,),(0,),(0,),(0,))
  elif family=='gromark_primer':menu=itertools.product(ALP,(0,1),(0,1),(0,),(0,),(0,1))
  elif family=='lc4_nonce':menu=itertools.product(ALP,(0,1),(0,1),(0,),(0,),(0,1))
  else:menu=itertools.product(ALP,(0,),(0,),(0,),(0,),(0,))
  for an,dm,x,y,z,mixed in menu:
   for frame in ['full','c0_metadata','body16']:
    out.append(dict(id='B%04d'%(len(out)+1),family=family,alphabet=an,dm=dm,x=x,y=y,z=z,mixed=mixed,frame=frame))
 return out

class Unsupported(Exception):pass
class Engine:
 def __init__(self,j,pair):
  self.j=j;self.key=key=pair['key'];self.iv=iv=pair['iv'];A=ALP[j['alphabet']]
  self.A=base.old.mixed(key,A) if j['mixed'] else A;self.m=len(A);self.D=base.old.CORE['deck']['initial_deck'](key,['numericmix','columnar'][j['dm']]);self.inv={c:i for i,c in enumerate(self.D)}
  self.R=list(range(1,self.m+1)) if not j['x'] else [1+81*i//(self.m-1) for i in range(self.m)];self.ri={r:i for i,r in enumerate(self.R)};f=j['family']
  if f=='chaocipher_two_discs':self.right=base.old.CORE['deck']['initial_deck'](iv,['numericmix','columnar'][j['y']])
  elif f=='xgak_deck_action':self.actions=base.old.CORE['xgak']['action_bank'](base.old.CORE['xgak']['q_bank'](iv,['unicode_sort','sha256_sort'][j['y']]))
  elif f=='plaintext_autokey_primer':
   if any(c not in ex.P82 for c in iv):raise Unsupported()
   self.primer=[ex.P82.index(c) for c in iv];self.h=ex.defs('tier1_plaintext_feedback_autokey.py',['encode','decode'])
  elif f=='gromark_primer':
   self.n=self.m if j['dm']==0 else 82;self.symbols=self.A+''.join(chr(0xE000+i) for i in range(self.n-self.m))
   if any(c not in self.A for c in key+iv) or len(set(iv))<5:raise Unsupported()
   self.gro=base.old.CORE['gro']['column_alphabet'](self.symbols,key);self.primer=base.old.CORE['gro']['column_alphabet'](self.symbols,iv)['primer']
   self.sigma=base.old.CORE['deck']['initial_deck'](key,'numericmix') if j['x'] else list(range(83));self.rank={v:i for i,v in enumerate(self.sigma)}
  elif f=='lc4_nonce':
   self.n=self.m if j['dm']==0 else 82;self.symbols=self.A+''.join(chr(0xE000+i) for i in range(self.n-self.m));self.grid=[self.symbols.index(c) for c in base.old.mixed(key,self.symbols)];self.shape=(3,9) if self.n==27 else (5,6) if self.n==30 else (2,41)
   if any(c not in self.A for c in iv):raise Unsupported()
   self.nonce=[self.A.index(c) for c in iv];self.sigma=base.old.CORE['deck']['initial_deck'](key,'numericmix') if j['x'] else list(range(83));self.rank={v:i for i,v in enumerate(self.sigma)}
  elif f=='chameleon_iv':
   self.h=ex.defs('tier1_chameleon_gap.py',['shuffle','make','init','step_encode','step_decode']);self.mod=self.h['make'](key,{'alphabet':lambda word,kind:self.D,'invert':lambda d:[d.index(c) for c in range(83)]});self.header=[ord(c)%83 for c in iv[:16]]
   if len(self.header)!=16:raise Unsupported()
 def crypt(self,data,previous,decrypt=True):
  j=self.j;f=j['family'];A=self.A;m=self.m
  if f=='chaocipher_two_discs':
   h=base.old.CORE['chao'];raw=h['decipher'](data,self.D,self.right,j['z']) if decrypt else h['encipher']([self.R[A.index(c)] for c in data],self.D,self.right,j['z'])
   return [A[self.ri[x]] if x in self.ri else None for x in raw] if decrypt else raw
  if f=='xgak_deck_action':
   d=self.D[:];out=[]
   for x in data:
    r=d.index(x) if decrypt else self.R[A.index(x)];out.append(A[self.ri[r]] if decrypt and r in self.ri else None if decrypt else d[r]);d=[d[i] for i in self.actions[r]]
   return out
  if f=='plaintext_autokey_primer':
   if decrypt:return [ex.P82[p] if p is not None else None for p in self.h['decode']([previous]+list(data),[self.inv[c] for c in range(83)],self.primer)[0]]
   return self.h['encode']([ex.P82.index(c) for c in data],self.D,self.primer,previous)[1:]
  if f in ['gromark_primer','lc4_nonce']:
   out=[];prev=previous
   if f=='gromark_primer':stream=base.old.CORE['gro']['running_key'](self.primer,len(data))
   else:
    s=base.old.CORE['lc4']['state'](self.grid,*self.shape)
    for p in self.nonce:base.old.CORE['lc4']['core_step'](s,p)
   for i,x in enumerate(data):
    if decrypt:
     q=(self.rank[x]-self.rank[prev])%83;prev=x
     if not 1<=q<=self.n:
      out.append(None)
      if f=='lc4_nonce':return out+[None]*(len(data)-len(out))
      continue
     inner=q-1;p=(self.gro['C'].index(self.symbols[inner])-stream[i])%self.n if f=='gromark_primer' else base.old.CORE['lc4']['core_step'](s,inner,inverse=True)
     out.append(A[p] if p<m else None)
    else:
     p=A.index(x);inner=self.symbols.index(self.gro['C'][(p+stream[i])%self.n]) if f=='gromark_primer' else base.old.CORE['lc4']['core_step'](s,p)
     prev=self.sigma[(self.rank[prev]+inner+1)%83];out.append(prev)
   return out
  s,_=self.h['init'](self.mod,self.header);prev=self.inv[previous];out=[]
  for x in data:
   if decrypt:
    now=self.inv[x];q=(now-prev)%83;prev=now
    if q==0:return out+[None]*(len(data)-len(out))
    out.append(ex.P82[self.h['step_decode'](q-1,s,self.mod['J'])])
   else:
    q=self.h['step_encode'](ex.P82.index(x),s,self.mod['J']);prev=(prev+1+q)%83;out.append(self.D[prev])
  return out

def score(texts,lens,models):
 scores=[0.,0.];valid=0
 for text,length in zip(texts,lens):
  a=b=30;prefix=t._prefix(text,base.CHARS);valid+=len(prefix)
  for c in prefix:
   z=base.CHARS.index(c)
   for lang in range(2):scores[lang]+=models[lang,a,b,z]
   a,b=b,z
  for lang in range(2):scores[lang]-=20*(length-len(prefix))
 return max(scores)/sum(lens),valid

def run():
 t.guard();menu=jobs();ps=pairs();models=np.load(base.GEN/'ngrams.npy');controls=collections.Counter();unsupported=collections.Counter();supported=[];text='THE EYES RETURN TO THE WORLD'
 for j,p in itertools.product(menu,ps):
  t.guard()
  try:e=Engine(j,p)
  except Unsupported:unsupported[j['family']]+=1;continue
  c=e.crypt(text,37,False);assert ''.join(e.crypt(c,37,True))==text,(j,p)
  controls[j['family']]+=1;supported.append((j,p))
 t.save('PAIR_PROTOCOL.json',dict(utc=t.utc(),pairs=ps,jobs=menu,pre_target_source_roundtrips=dict(controls),constructor_unsupported=dict(unsupported),derivations={'chaocipher_two_discs':'First phrase derives left label disc, second derives right label disc, numericmix/columnar independently; dense/spread palette and nadir41/42.','xgak_deck_action':'First phrase derives numericmix/columnar deck; second derives unicode_sort/sha256_sort action bank.','plaintext_autokey_primer':'First phrase derives numericmix/columnar label book; second phrase indexes exact unchanged82-character carrier to derive primer.','gromark_primer':'First phrase derives existing column alphabet; second phrase derives its first5 column ranks modulo10; intended alphabet or82-slot reservoir and identity/numericmix outer labels.','lc4_nonce':'First phrase derives initial LC4 grid; second is known plaintext nonce consumed by core_step before observed text, carrying marker/grid. m27,m30 or82 reservoir; identity/numericmix outer labels. Nonce characters outside intended alphabet are UNSUPPORTED.','chameleon_iv':'First phrase derives unchanged Chameleon key; first16 ASCII bytes of second, reduced individually modulo83, supply16-symbol init header. This is a declared phrase-IV adaptation, not executable evidence.'},alphabets=ALP,frames=['full','c0_metadata','body16'],rank='Inherited English/Finnish trigram likelihood, first invalid small-alphabet position and suffix=-20; diagnostic only.',gate_credit=0))
 messages=t.eye();results=[];counts=collections.defaultdict(collections.Counter)
 for j,p in supported:
  t.guard();e=Engine(j,p);start={'full':0,'c0_metadata':1,'body16':16}[j['frame']];texts=[];lens=[]
  for n,lim in zip(t.NAMES,t.LIMITS):
   wire=messages[n][start:start+lim];prev=messages[n][start-1] if start else 0;texts.append(e.crypt(wire,prev));lens.append(len(wire))
  s,v=score(texts,lens,models);counts[j['family']]['executed']+=1;counts[j['family']]['all_openings_valid']+=v==sum(lens)
  results.append(dict(job=j,pair=p,score=s,valid_slots=v))
 selected=[]
 for family in counts:selected+=sorted([r for r in results if r['job']['family']==family],key=lambda r:-r['score'])[:20]
 displays=[]
 for r in selected:
  t.guard();j=r['job'];e=Engine(j,r['pair']);start={'full':0,'c0_metadata':1,'body16':16}[j['frame']];texts=[]
  for n in t.NAMES:
   wire=messages[n][start:];prev=messages[n][start-1] if start else 0;chars=e.crypt(wire,prev);pref=''
   for ch in chars:
    if not isinstance(ch,str) or ch not in e.A:break
    pref+=ch
   assert e.crypt(pref,prev,False)==wire[:len(pref)]
   texts.append(dict(message=n,text=''.join(ch if ch is not None else '�' for ch in chars),valid_prefix=pref,complete_small_alphabet=len(pref)==len(wire),prefix_reencrypt=True))
  displays.append(dict(**r,messages=texts))
 t.save('generated/PAIR_TOP.json',displays);t.save('PAIRS.json',dict(status='COMPLETE',utc=t.utc(),declared=len(menu)*len(ps),supported=len(supported),unsupported=sum(unsupported.values()),by_family={k:dict(v) for k,v in counts.items()},source_roundtrips=sum(controls.values()),selected=len(displays),all_selected_prefixes_reencrypt=True,reading_pending=True,gate_credit=0));print('PAIRS',len(menu)*len(ps),len(supported),flush=True)

if __name__=='__main__':t.END=time.monotonic()+900;run()
