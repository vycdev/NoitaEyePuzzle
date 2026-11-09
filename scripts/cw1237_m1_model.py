"""Literal M1 AF rules and independent physical replay."""
from cw1237_common import *
DESIGNS={'BEATTY17':17,'COSTAS19':19,'STERN17':17,'PROUHET13':13}
defs(ROOT/'scripts/m101_1175_models.py',{'permutation','independent_permutation','fractions'},globals())
defs(ROOT/'scripts/m97_1149_models.py',{'chart'},globals())
def config(r=3):
 cfg=read(ROOT/'results/letterphase_1180_20261107/DECODER_FREEZE1180.json')['model'].copy();cfg.update(family='M1',r=r,tau_values=list(range(r)),clock='phase=(AF base clock+tau[previous letter])modP; BOS0; reset previous letter at every body; no reset at49');cfg['AF_total_paid_bits']=cfg['total_paid_bits'];cfg['mechanical_schedules']*=r**27;cfg['mechanical_paid_bits']+=27*math.log2(r);cfg['total_paid_bits']+=27*math.log2(r);cfg['first_moment_crossover']=cfg['total_paid_bits']/math.log2(83/27);cfg['counting_first_death_estimate']=cfg['first_moment_crossover'];return cfg

def draw(seed,cfg):
 rng=random.Random(seed);key={k:rng.choice(cfg[v])for k,v in [('period','periods'),('rank','ranks'),('multiplier','multipliers'),('power','powers'),('shift','shifts')]};key['offsets']=[rng.choice(v)for v in cfg['body_offsets']];key['tau']=[rng.randrange(cfg['r'])for _ in range(27)];sig=list(range(83));rng.shuffle(sig);return key,sig

def legal(cfg,key,sigma):return sorted(sigma)==list(range(83))and all(key[k]in cfg[v]for k,v in [('period','periods'),('rank','ranks'),('multiplier','multipliers'),('power','powers'),('shift','shifts')])and len(key['offsets'])==9 and all(x in vs for x,vs in zip(key['offsets'],cfg['body_offsets']))and len(key['tau'])==27 and all(v in range(cfg['r'])for v in key['tau'])
@lru_cache(None)
def T(P,k,u,e,c,b,post,j):
 p=permutation('PROUHET13',(j+P*k)%13,(j+P*k)//13);C=chart(b);return tuple(C[p[(u*pow(a+1,e,83)+c)%83]]if post else p[(u*pow(a+1,e,83)+c)%83]for a in range(27))
def encode(cfg,key,sigma,pt):
 assert legal(cfg,key,sigma);rows=[]
 for b,row in enumerate(pt):
  rr=[]
  for t,a in enumerate(row):
   base=t if t<49 else t-ALIGN[b]+key['offsets'][b];j=(base+(key['tau'][row[t-1]]if t else 0))%key['period'];rr.append(sigma[T(key['period'],key['rank'],key['multiplier'],key['power'],key['shift'],b,t>=49,j)[a]])
  rows.append(rr)
 return rows

def replay(cfg,key,sigma,pt):
 assert legal(cfg,key,sigma);rows=[]
 for b,row in enumerate(pt):
  rr=[]
  for t,a in enumerate(row):
   base=t if t<49 else t-ALIGN[b]+key['offsets'][b];h=(base+(key['tau'][row[t-1]]if t else 0))%key['period']+key['period']*key['rank'];x=(key['multiplier']*pow(a+1,key['power'],83)+key['shift'])%83;z=(x+7*h+5)%83;score=(z.bit_count()%(1+h%6),z);rank=sum((((y+7*h+5)%83).bit_count()%(1+h%6),(y+7*h+5)%83)<score for y in range(83))
   if t>=49 and b:
    e=2*b+1
    while math.gcd(e,82)!=1:e+=1
    rank=(pow((rank+3*b)%83,e,83)+b*b)%83
   rr.append(sigma[rank])
  rows.append(rr)
 return rows

def result_key(o):return o['key']|dict(tau=o['tau'])
def check(o,cfg,ct):
 if o['status']=='SAT':assert replay(cfg,result_key(o),o['sigma'],o['plaintext'])==ct
 if o.get('prefix_witness'):
  p=o['prefix_witness'];assert not(o['status']=='UNSAT'and list(map(len,p['plaintext']))==list(map(len,ct))),'Full prefix witness contradicts UNSAT';assert replay(cfg,result_key(p),p['sigma'],p['plaintext'])==[row[:len(pr)]for row,pr in zip(ct,p['plaintext'])]
