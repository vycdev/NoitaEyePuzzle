"""Eight literal text-dependent puzzle clocks with a reusable context table."""
from jf1190_common import *
DESIGN_LIST=['PAIR2','PAIR3','RESET2','RESET3','VOWEL3','SPACE3','COUNT3','WORD3']
VOWELS=[ABC.index(a) for a in 'aeiouy']

def contexts(name,A=27):
 if name.startswith(('PAIR','RESET','COUNT')):return [(a,b)for a in range(A)for b in range(A)]
 if name.startswith('VOWEL'):return [(a,b)for a in range(A)for b in range(6)]
 if name.startswith('SPACE'):return [(A-1,0)]+[(a,b)for a in range(A-1)for b in range(1,A)]
 if name.startswith('WORD'):return [(a,b)for a in range(A-1)for b in range(A-1)]
 raise ValueError(name)

def config(name):
 cfg=read(ROOT/'results/letterphase_1180_20261107/DECODER_FREEZE1180.json')['model'].copy();r=int(name[-1]);n=len(contexts(name));reachable=n-30 if name.startswith('VOWEL')else n;tb=reachable*math.log2(r)
 cfg.update(family=name,r=r,table_entries=n,reachable_table_entries=reachable,context_pairs=contexts(name),AF_total_paid_bits=cfg['total_paid_bits'],table_paid_bits=tb,nominal_counting_only=True,alias_scope='AF canonical rank/shared-shift quotient inherited. Context values numeric, no r! quotient. Unreachable vowel contexts are observational aliases, canonicalized0 in fresh draws/completions and not paid; raw legal keys may carry ignored values. Unused-on-a-packet entries are observational aliases; further clock/naming aliases not assumed absent. Counting horizon is an upper-bound first-moment diagnostic, not a recovery or identifiability proof.')
 cfg['mechanical_paid_bits']+=tb;cfg['total_paid_bits']+=tb;cfg['counting_horizon']=cfg['total_paid_bits']/math.log2(83/27)
 cfg['AF_mechanical_schedules']=cfg['mechanical_schedules'];cfg['table_choices']=r**reachable;cfg['mechanical_schedules']*=cfg['table_choices'];cfg['first_moment_crossover']=cfg['counting_horizon'];cfg['counting_first_death_estimate']=cfg['counting_horizon']
 return cfg

def state0(name):return (-1,0 if name.startswith(('SPACE','COUNT'))else -1)
def ctx(name,state,t,A=27):
 if name.startswith('RESET')and t in (28,36):state=state0(name)
 return state,state if state in _index(name,A)else None
@lru_cache(None)
def _index(name,A=27):return {p:i for i,p in enumerate(contexts(name,A))}
def advance(name,state,a,A=27):
 p,b=state
 if name.startswith(('PAIR','RESET')):return a,p
 if name.startswith('VOWEL'):return a,VOWELS.index(a)if a in VOWELS else b
 if name.startswith('SPACE'):return a,0 if a==A-1 else min(A-1,b+1)
 if name.startswith('COUNT'):return a,(b+int(a in VOWELS))%A
 if name.startswith('WORD'):return a,-1 if a==A-1 else a if b<0 else b
 raise ValueError(name)
def draw(seed,cfg):
 rng=random.Random(seed);key={k:rng.choice(cfg[v])for k,v in [('period','periods'),('rank','ranks'),('multiplier','multipliers'),('power','powers'),('shift','shifts')]};key['offsets']=[rng.choice(v)for v in cfg['body_offsets']];key['tau']=[rng.randrange(cfg['r'])for _ in range(cfg['table_entries'])];sig=list(range(83));rng.shuffle(sig)
 if cfg['family'].startswith('VOWEL'):
  for i,(a,b)in enumerate(contexts(cfg['family'])):
   if a in VOWELS and b!=VOWELS.index(a):key['tau'][i]=0
 return key,sig
@lru_cache(None)
def ranks(h):
 order=sorted(range(83),key=lambda x:(((x+7*h+5)%83).bit_count()%(1+h%6),(x+7*h+5)%83));out=[0]*83
 for i,x in enumerate(order):out[x]=i
 return tuple(out)
@lru_cache(None)
def chartrow(b):return tuple(chart(b))
@lru_cache(None)
def sites(u,e,c):return tuple((u*pow(a+1,e,83)+c)%83 for a in range(27))
def legal(cfg,key,sigma):
 return sorted(sigma)==list(range(83))and all(key[k]in cfg[v]for k,v in [('period','periods'),('rank','ranks'),('multiplier','multipliers'),('power','powers'),('shift','shifts')])and len(key['offsets'])==9 and all(x in vs for x,vs in zip(key['offsets'],cfg['body_offsets']))and len(key['tau'])==cfg['table_entries']and all(v in range(cfg['r'])for v in key['tau'])
def encode(cfg,key,sigma,pt):
 assert legal(cfg,key,sigma);name=cfg['family'];ix=_index(name);ss=sites(key['multiplier'],key['power'],key['shift']);out=[]
 for b,row in enumerate(pt):
  state=state0(name);rr=[]
  for t,a in enumerate(row):
   state,p=ctx(name,state,t);v=key['tau'][ix[p]]if p is not None else 0;base=t if t<49 else t-ALIGN[b]+key['offsets'][b];h=(base+v)%key['period']+key['period']*key['rank'];z=ranks(h)[ss[a]]
   if t>=49:z=chartrow(b)[z]
   rr.append(sigma[z]);state=advance(name,state,a)
  out.append(rr)
 return out
