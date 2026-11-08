"""Frozen finite-state puzzle clocks. No plaintext or ciphertext is read on import."""
from m106_1204_common import *
PERSONAS=['optical tweezer trap-stiffness calibrator','palynological tetrad separation technician','pneumatic player-piano tracker restorer','lichen thallus growth-front mapper','kinetic origami crease-sequence analyst','snowflake riming habit classifier']
ABC='abcdefghijklmnopqrstuvwxyz '
def cls(a):return 2 if a==26 else 0 if ABC[a]in 'aeiouy'else 1
def basecfg():return read(ROOT/'results/letterphase_1180_20261107/DECODER_FREEZE1180.json')['model']
ROWS=[('DELAY2','two-back class delay',False),('SATURATE3','clipped bidirectional class integrator',True),('REFRACT3','trigger with refractory countdown',True),('PATTERN4','overlapping VCV prefix automaton',True),('RECENCY6','three-class move-to-front order',True),('PARITY8','independent three-class parity register',True),('PAIRXOR3','two-class-history modular checksum',False),('COUNT5','vowel count modulo five',False),('WORDPOS4','word-position residue',False),('STEPFEED3','previous-step affine feedback',True),('LATCHCOUNT9','prefix-frozen counter plus reset fast class',False),('LATCHREF9','prefix-frozen counter plus refractory fast state',False)]

def initial(name):return (0,1)if name=='PFXWORD7'else (0,0)if name in ('DELAY2','PAIRXOR3','LATCHCOUNT9','LATCHREF9')else (0,1,2)if name=='RECENCY6'else 0

def states(name):
 if name=='PFXWORD7':return list(itertools.product(range(7),range(2)))
 if name.startswith('PFX'):return list(range(11 if name=='PFXORDER11'else 7))
 if name in ('DELAY2','PAIRXOR3','LATCHCOUNT9','LATCHREF9'):return list(itertools.product(range(3),repeat=2))
 if name=='RECENCY6':return list(itertools.permutations(range(3)))
 return list(range(dict(SATURATE3=3,REFRACT3=3,PATTERN4=4,PARITY8=8,COUNT5=5,WORDPOS4=4,STEPFEED3=3)[name]))

def reset(name,s):return s if name.startswith('PFX')else (s[0],0)if name.startswith('LATCH')else initial(name)

def transition(name,s,a,t):
 c=cls(a)
 if name.startswith('PFX'):
  if name=='PFXWORD7':return ((s[0]+(a+1 if s[1]and a!=26 else 0))%7 if t<24 else s[0],int(a==26))
  if t>=24:return s
  if name=='PFXCOUNT7':return (s+(c==0))%7
  if name=='PFXHASH7':return (3*s+c+1)%7
  if name=='PFXORDER11':return (3*s+a+1)%11
  raise ValueError(name)
 if name in ('DELAY2','PAIRXOR3'):return (c,s[0])
 if name=='SATURATE3':return 1 if c==2 else min(2,s+1)if c==0 else max(0,s-1)
 if name=='REFRACT3':return s-1 if s else 2 if c==0 else 0
 if name=='PATTERN4':
  if c==2:return 0
  pattern=[0,1,0];w=pattern[:s]+[c]
  return max(k for k in range(4)if k<=len(w)and (not k or w[-k:]==pattern[:k]))
 if name=='RECENCY6':return (c,)+tuple(x for x in s if x!=c)
 if name=='PARITY8':return s^(1<<c)
 if name=='COUNT5':return (s+(c==0))%5
 if name=='WORDPOS4':return 0 if c==2 else (s+1)%4
 if name=='STEPFEED3':return (2*s+c+1)%3
 if name.startswith('LATCH'):
  slow,fast=s;slow=(slow+(c==0))%3 if t<24 else slow
  fast=c if name=='LATCHCOUNT9'else fast-1 if fast else 2 if c==0 else 0
  return (slow,fast)
 raise ValueError(name)

def context(name,s):
 if name=='PFXWORD7':return s[0]
 if name=='DELAY2':return s[1]
 if name=='PAIRXOR3':return (s[0]+s[1])%3
 return states(name).index(s)

def designs(round_=1):
 rows=ROWS if round_==1 else [('PFXCOUNT7','prefix-frozen vowel count modulo seven',False),('PFXHASH7','prefix-frozen affine class hash modulo seven',False),('PFXORDER11','prefix-frozen affine ordered-letter hash modulo eleven',False),('PFXWORD7','prefix-frozen word-initial sum modulo seven',False)]
 out=[]
 for i,(name,desc,new)in enumerate(rows):
  ss=states(name);ix={s:i for i,s in enumerate(ss)};con=[context(name,s)for s in ss];n=max(con)+1
  cfg=basecfg();extra=n*math.log2(3)if round_==1 else 0
  r=3 if round_==1 else n;steps=[0,4,9]if round_==1 else list(range(n))if n==11 else [0,2,4,6,8,10,12]
  cfg.update(name=name,description=desc,exact_new=new,persona=PERSONAS[i//2]if round_==1 else PERSONAS[i],r=r,steps=steps,S=len(ss),contexts=n,initial=ix[initial(name)],reset=[ix[reset(name,s)]for s in ss],context=con,trans_early=[[ix[transition(name,s,a,0)]for a in range(27)]for s in ss],trans_late=[[ix[transition(name,s,a,24)]for a in range(27)]for s in ss],resets=[28,36],copy_start_reset=True,clock_paid_bits=extra)
  if round_==2:cfg['tau_fixed']=list(range(n))
  cfg['mechanical_paid_bits']+=extra;cfg['total_paid_bits']+=extra;cfg['counting_horizon']=cfg['total_paid_bits']/math.log2(83/27)
  cfg['log2_expected_tuples_255']=cfg['total_paid_bits']-255*math.log2(83/27);cfg['log2_expected_tuples_1027']=cfg['total_paid_bits']-1027*math.log2(83/27)
  cfg['expected_tuples_255']=2**cfg['log2_expected_tuples_255'];cfg['expected_tuples_1027']=2**cfg['log2_expected_tuples_1027']
  cfg['new2020_bar_pass']=cfg['log2_expected_tuples_255']>=0
  out.append(cfg)
 return out

@lru_cache(None)
def rankperm(h):
 order=sorted(range(83),key=lambda x:(((x+7*h+5)%83).bit_count()%(1+h%6),(x+7*h+5)%83));v=[0]*83
 for r,x in enumerate(order):v[x]=r
 return v
@lru_cache(None)
def chart(b):
 e=2*b+1
 while math.gcd(e,82)!=1:e+=1
 return [(pow((x+3*b)%83,e,83)+b*b)%83 if b else x for x in range(83)]
def before(cfg,s,b,t):return cfg['reset'][s]if t in cfg['resets']or(cfg['copy_start_reset']and t==ALIGN[b])else s
def advance(cfg,s,a,t):return cfg['trans_early'if t<24 else'trans_late'][s][a]
def draw(seed,cfg):
 rng=random.Random(seed);key={a:rng.choice(cfg[b])for a,b in [('period','periods'),('rank','ranks'),('multiplier','multipliers'),('power','powers'),('shift','shifts')]};key['offsets']=[rng.choice(v)for v in cfg['body_offsets']];key['tau']=cfg.get('tau_fixed')or[rng.randrange(cfg['r'])for _ in range(cfg['contexts'])];return key,rng.sample(range(83),83)
def legal(cfg,key,sigma):
 assert sorted(sigma)==list(range(83))
 for a,b in [('period','periods'),('rank','ranks'),('multiplier','multipliers'),('power','powers'),('shift','shifts')]:assert key[a]in cfg[b]
 assert len(key['offsets'])==9 and all(x in vs for x,vs in zip(key['offsets'],cfg['body_offsets']))
 assert len(key['tau'])==cfg['contexts']and all(type(v)is int and 0<=v<cfg['r']for v in key['tau'])
 if 'tau_fixed'in cfg:assert key['tau']==cfg['tau_fixed']
def encode(cfg,key,sigma,pt):
 legal(cfg,key,sigma);out=[];sites=[(key['multiplier']*pow(a+1,key['power'],83)+key['shift'])%83 for a in range(27)]
 for b,row in enumerate(pt):
  s=cfg['initial'];rr=[]
  for t,a in enumerate(row):
   s=before(cfg,s,b,t);v=0 if t==0 else cfg['steps'][key['tau'][cfg['context'][s]]];base=t if t<49 else t-ALIGN[b]+key['offsets'][b]
   z=rankperm((base+v)%key['period']+key['period']*key['rank'])[sites[a]]
   rr.append(sigma[chart(b)[z]if t>=49 else z]);s=advance(cfg,s,a,t)
  out.append(rr)
 return out

def replay(cfg,key,sigma,pt):
 # Scalar physical replay uses named state rules and literal rank counts,
 # independently of all serialized state and rank lookup tables.
 legal(cfg,key,sigma);name=cfg['name'];out=[];ss=states(name)
 for b,row in enumerate(pt):
  s=initial(name);rr=[]
  for t,a in enumerate(row):
   if t in (28,36)or t==ALIGN[b]:s=reset(name,s)
   if name=='PFXCOUNT7':
    # Independent closed expression: no DFA table, context lookup or shared
    # state-update helper participates in the admitted clock's certificate.
    count=sum(x in (0,4,8,14,20,24)for x in row[:min(t,24)])%7
    off=2*count
   else:off=0 if t==0 else cfg['steps'][key['tau'][context(name,s)]]
   base=t if t<49 else t-ALIGN[b]+key['offsets'][b];h=(base+off)%key['period']+key['period']*key['rank'];x=(key['multiplier']*pow(a+1,key['power'],83)+key['shift'])%83
   z=(x+7*h+5)%83;score=(z.bit_count()%(1+h%6),z);g=sum((((y+7*h+5)%83).bit_count()%(1+h%6),(y+7*h+5)%83)<score for y in range(83))
   if t>=49 and b:
    e=2*b+1
    while math.gcd(e,82)!=1:e+=1
    g=(pow((g+3*b)%83,e,83)+b*b)%83
   rr.append(sigma[g])
   if name!='PFXCOUNT7':s=transition(name,s,a,t)
  out.append(rr)
 return out

def resultkey(o):return o['key']|dict(tau=o['tau'])
def valid(o,cfg,ct):
 assert list(map(len,o['plaintext']))==list(map(len,ct));assert replay(cfg,resultkey(o),o['sigma'],o['plaintext'])==ct
 return True

def grade(o,cfg,answer,cap=1800):
 if o['status']!='SAT':return dict(status=o['status'],correct=None,gate_success=False,seconds=o.get('seconds'))
 valid(o,cfg,answer['ciphertext']);assert replay(cfg,answer['key'],answer['sigma'],answer['plaintext'])==answer['ciphertext']
 correct=sum(x==y for a,b in zip(o['plaintext'],answer['plaintext'])for x,y in zip(a,b));n=sum(map(len,answer['plaintext']))
 timely=o.get('seconds',float('inf'))<=cap
 return dict(status='SAT',correct=correct,total=n,accuracy=correct/n,residuals=n-correct,equivalence_certified=True,exact_reencryption=True,within_cap=timely,gate_success=correct/n>=.98 and timely,seconds=o.get('seconds'))
