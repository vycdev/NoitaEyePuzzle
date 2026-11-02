"""Separate A30 v3.1 finite feature family; no changes to frozen A27 code."""
from common918 import *
from source917 import gibbs
from salad917 import salad
from adversaries917 import structured,validate_plan
from filler917 import BOOKCACHE,Book
KINDS=['NATURAL','NONE','WORD_SALAD','DICTIONARY','REFRAIN','NUMBERS','MARKOV']
TAGMODES=['S2','S3','H2','H3'];TAGALPHAS=[1.,10.,100.];BETAS=[0.,.5,1.,2.,4.];NUMCAPS=[.05,.10,.15,.20,.30]
HBOOKS=[13663,10863];MORPH=None
BASE30=read(D917/'generated/pins/904/CALIBRATION.json')['rules']['30']

def numeral_lexicon():
 ones='nolla yksi kaksi kolme neljä viisi kuusi seitsemän kahdeksan yhdeksän'.split()
 def card(n):
  if n<10:return ones[n]
  if n==10:return 'kymmenen'
  if n<20:return ones[n-10]+'toista'
  if n<100:return ones[n//10]+'kymmentä'+(ones[n%10] if n%10 else '')
  return ('sata' if n//100==1 else ones[n//100]+'sataa')+(card(n%100) if n%100 else '')
 ords='ensimmäinen toinen kolmas neljäs viides kuudes seitsemäs kahdeksas yhdeksäs'.split()
 stems='yhdes kahdes kolmas neljäs viides kuudes seitsemäs kahdeksas yhdeksäs'.split()
 def ordinal(n):
  if n<10:return ords[n-1]
  if n==10:return 'kymmenes'
  if n<20:return stems[n-11]+'toista'
  return stems[n//10-1]+'kymmenes'+(ords[n%10-1] if n%10 else '')
 # Explicit irregular forms are fixed in code before C/H.
 irregular='yhtä yhtäkin yhden yhdellä yhdelle yhdestä yhdessä yhtenä yhdeksi kahta kahden kahdella kahdelle kahdesta kahdessa kahtena kahdeksi kolmea kolmen kolmella neljää neljän viittä viiden kuutta kuuden seitsemää seitsemän kahdeksaa kahdeksan yhdeksää yhdeksän kymmentä kymmenen ensimmäistä ensimmäisen ensimmäisellä toista toisen toisella kolmatta kolmannen kolmannella'.split()
 roots={card(n) for n in range(1000)}|{ordinal(n) for n in range(1,100)}|set('tuhat tuhatta tuhatten tuhannen tuhannes miljoona miljoonaa miljoonan miljoonas'.split())|set(irregular)
 suffixes=['','n','a','ä','ssa','ssä','sta','stä','lla','llä','lta','ltä','lle','na','nä','ksi','tta','ttä','ineen','kin','kaan','kään']
 return {w+s for w in roots for s in suffixes}
NUMLEX=numeral_lexicon()

def tag(w,mode):
 k=int(mode[1]);return 'W:'+w if mode[0]=='H' and models(30)['counts'].get(w,0)>=20 else 'S:'+w[-k:]

def morph_models():
 global MORPH
 if MORPH is None:
  texts=[(D917/f'generated/pins/books/text{bid}.txt').read_text().split() for bid in SETS[30]['T']];MORPH={}
  for mode in TAGMODES:
   ts=[[tag(w,mode) for w in ws] for ws in texts];un=collections.Counter(w for ws in ts for w in ws);bi=collections.Counter((u,v) for ws in ts for u,v in zip(ws,ws[1:]));MORPH[mode]=(un,bi,sum(un.values()),len(un))
 return MORPH

def features31(pt):
 f=features_v3(pt,30);ms=morph_models();values={f'{mode}:{a}':0. for mode in TAGMODES for a in TAGALPHAS};nt=0;num=0;npair=0;abc=alphabet(30)
 for body in pt:
  ws=[w for w in ''.join(abc[x] for x in body).split(' ')[1:-1] if w];nt+=len(ws);num+=sum(w in NUMLEX for w in ws);npair+=max(0,len(ws)-1)
  for mode,(un,bi,N,V) in ms.items():
   ts=[tag(w,mode) for w in ws]
   for u,v in zip(ts,ts[1:]):
    p=(un.get(v,0)+.1)/(N+.1*(V+1));c=un.get(u,0);b=bi.get((u,v),0)
    for a in TAGALPHAS:values[f'{mode}:{a}']+=math.log((b+a*p)/(c+a)/p)
 f.update(numeric_tokens=num,numeric_fraction=num/max(1,nt),morph_llr={k:v/max(1,npair) for k,v in values.items()});return f

def score31(f,r):return f['llr'][str(r['word_alpha'])]+r['beta']*f['morph_llr'][f"{r['tag_mode']}:{r['morph_alpha']}"]
def accepts31(f,r):
 return f['score']>=BASE30['ngram_floor'] and f['unigram_cost']+2*f['oov_chars']<=BASE30['word_ceiling'] and f['repeat_trigram_fraction']<=r['repeat_ceiling'] and f['ascending_pair_fraction']<=r['ascending_ceiling'] and f['numeric_fraction']<=r['numeric_cap'] and score31(f,r)>=r['order_floor']

def install_hbooks():
 for bid in HBOOKS:
  bk=Book.__new__(Book);bk.bid=bid;bk.A=30;bk.text=(G/f'text{bid}.txt').read_text();bk.seq=np.load(G/f'seq{bid}.npy');bk.starts=np.asarray([m.start() for m in re.finditer(r'(?<!\S)\S',bk.text)],np.int64);bk.cache={};BOOKCACHE[bid]=bk

def packet31(kind,i,stage):
 seed=({'C':918800000,'H':918900000}[stage])+10000*KINDS.index(kind)+i
 if kind=='NATURAL':
  bs=SETS[30]['C'] if stage=='C' else HBOOKS;pt=natural(30,bs[i%len(bs)],seed)['plaintext']
 elif kind=='NONE':pt=gibbs(30,seed)[0]
 elif kind=='WORD_SALAD':pt=salad(30,seed)
 else:pt=structured(30,kind,seed)
 validate_plan(pt,30);return pt,seed
