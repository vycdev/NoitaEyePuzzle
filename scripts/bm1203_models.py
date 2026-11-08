"""M1-3 predecessor memory over three alternative public rank schedules."""
from bm1203_common import *
from functools import lru_cache
BASES=[('COSTAS19',1,19),('STERN17',2,17),('BEATTY17',0,17)]
@lru_cache(None)
def fractions():
 out=[]
 for n in range(1,84):
  a=b=1
  for c in bin(n)[3:]:
   if c=='0':b=a+b
   else:a=a+b
  out.append((a,b))
 return tuple(out)
def score_tuple(name,h,x):
 if name=='COSTAS19':return (pow(3,x+(7*h+3)%88,89),x)
 if name=='STERN17':
  a,b=fractions()[x];return ((a+(1+(11*h+7)%96)*b)%97,b,a,x)
 if name=='BEATTY17':return (((2*x+1)*(1+(13*h+29)%166))%167,x)
 z=(x+7*h+5)%83;return (z.bit_count()%(1+h%6),z)
def literal_score(name,h,x):
 if name=='COSTAS19':return (pow(3,(x+(7*h+3)%88)%88,89),x)
 if name=='STERN17':
  a=b=1
  for bit in format(x+1,'b')[1:]:
   if bit=='1':a+=b
   else:b+=a
  return ((a+(1+(11*h+7)%96)*b)%97,b,a,x)
 if name=='BEATTY17':return (((2*x+1)*(1+(13*h+29)%166))%167,x)
 z=(x+(7*h+5)%83)%83;return (sum(map(int,format(z,'b')))%(1+h%6),z)
@lru_cache(None)
def rankperm(name,h):
 order=sorted(range(83),key=lambda x:score_tuple(name,h,x));out=[0]*83
 for r,x in enumerate(order):out[x]=r
 return tuple(out)
@lru_cache(None)
def chart(b):
 e=2*b+1
 while math.gcd(e,82)!=1:e+=1
 return [((pow((x+3*b)%83,e,83)+b*b)%83)if b else x for x in range(83)]
def inactive(cfg,t):return t==0
def designs():
 base=read(ROOT/'results/letterphase_1180_20261107/DECODER_FREEZE1180.json')['model'];out=[]
 for name,bid,nominal in BASES:
  cfg={k:base[k]for k in ['periods','multipliers','powers','shifts','body_offsets']}
  cfg['ranks']=list(range(16))
  mechanical=math.prod([len(cfg[k])for k in ['periods','ranks','multipliers','powers','shifts']])*math.prod(map(len,cfg['body_offsets']))*3**27
  bits=math.lgamma(84)/math.log(2)+math.log2(mechanical)
  cfg.update(name='M1_'+name,base_name=name,base_id=bid,nominal_period=nominal,groups=list(range(27)),steps=[0,1,2],r=3,group_count=27,reset_interval=0,reset49=False,mechanical_schedules=mechanical,naming_paid_bits=math.lgamma(84)/math.log(2),total_paid_bits=bits,counting_horizon=bits/1.62,log2_expected_random_survivors_1027=bits-1.62*1027,rank_scope='All16 raw ranks; no Prouhet-only canonical quotient applied. Four AF clock periods retained; table definitions use h=j+P*k.')
  out.append(cfg)
 return out
def legal(cfg,key,sigma):
 assert sorted(sigma)==list(range(83))
 for a,b in [('period','periods'),('rank','ranks'),('multiplier','multipliers'),('power','powers'),('shift','shifts')]:assert key[a]in cfg[b]
 assert len(key['offsets'])==9 and all(v in cfg['body_offsets'][b]for b,v in enumerate(key['offsets']))
 assert len(key['tau'])==27 and all(type(v)is int and 0<=v<cfg['r']for v in key['tau'])
 assert all(key['tau'][a]==key['tau'][b]for a,b in itertools.combinations(range(27),2)if cfg['groups'][a]==cfg['groups'][b])
def draw(seed,cfg):
 rng=random.Random(seed);key={a:rng.choice(cfg[b])for a,b in [('period','periods'),('rank','ranks'),('multiplier','multipliers'),('power','powers'),('shift','shifts')]}
 key['offsets']=[rng.choice(v)for v in cfg['body_offsets']];tau=[rng.randrange(cfg['r'])for _ in range(cfg['group_count'])];key['tau']=[tau[g]for g in cfg['groups']]
 sigma=rng.sample(range(83),83);return key,sigma
@lru_cache(None)
def chart(b):
 e=2*b+1
 while math.gcd(e,82)!=1:e+=1
 return [((pow((x+3*b)%83,e,83)+b*b)%83)if b else x for x in range(83)]
def encode(cfg,key,sigma,pt):
 legal(cfg,key,sigma);rows=[]
 sites=[(key['multiplier']*pow(a+1,key['power'],83)+key['shift'])%83 for a in range(27)]
 for b,row in enumerate(pt):
  out=[]
  for t,a in enumerate(row):
   assert type(a)is int and 0<=a<27
   base=t if t<49 else t-ALIGN[b]+key['offsets'][b]
   v=0 if inactive(cfg,t)else cfg['steps'][key['tau'][row[t-1]]]
   h=(base+v)%key['period']+key['period']*key['rank'];g=rankperm(cfg['base_name'],h)[sites[a]]
   if t>=49:g=chart(b)[g]
   out.append(sigma[g])
  rows.append(out)
 return rows
def replay(cfg,key,sigma,pt):
 # Literal rank counts from separately rebuilt score tuples; no permutation cache.
 legal(cfg,key,sigma);rows=[]
 for b,row in enumerate(pt):
  out=[]
  for t,a in enumerate(row):
   base=t if t<49 else t-ALIGN[b]+key['offsets'][b]
   h=(base+(key['tau'][row[t-1]]if t else 0))%key['period']+key['period']*key['rank']
   site=(key['multiplier']*pow(a+1,key['power'],83)+key['shift'])%83
   score=literal_score(cfg['base_name'],h,site)
   g=sum(literal_score(cfg['base_name'],h,y)<score for y in range(83))
   if t>=49 and b:
    e=2*b+1
    while math.gcd(e,82)!=1:e+=1
    g=(pow((g+3*b)%83,e,83)+b*b)%83
   out.append(sigma[g])
  rows.append(out)
 return rows
def resultkey(o):return o['key']|dict(tau=o['tau'])
def valid(o,cfg,ct):
 assert list(map(len,o['plaintext']))==list(map(len,ct))
 assert encode(cfg,resultkey(o),o['sigma'],o['plaintext'])==ct
 assert replay(cfg,resultkey(o),o['sigma'],o['plaintext'])==ct
def grade(o,cfg,answer):
 if o['status']!='SAT':return dict(status=o['status'],correct=None,gate_success=False)
 valid(o,cfg,answer['ciphertext']);assert replay(cfg,answer['key'],answer['sigma'],answer['plaintext'])==answer['ciphertext']
 n=sum(x==y for rr,ss in zip(o['plaintext'],answer['plaintext'])for x,y in zip(rr,ss));total=sum(map(len,answer['plaintext']))
 return dict(status='SAT',correct=n,total=total,accuracy=n/total,residuals=total-n,equivalence_certified=True,exact_reencryption=True,gate_success=n/total>=.98)
