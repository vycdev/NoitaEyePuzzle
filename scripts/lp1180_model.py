"""Text-dependent PROUHET and affine source-site puzzle rules."""
from lp1180_common import *
def config_lp(steps=(1,2)):
 n=len(steps)**27;bits=math.log2(n);namebits=math.lgamma(84)/math.log(2)
 return dict(family='LP',periods=[13],ranks=[0],multipliers=[1],powers=[5],body_offsets=[[0]]*9,steps=list(steps),mechanical_schedules=n,mechanical_paid_bits=bits,naming_paid_bits=namebits,total_paid_bits=bits+namebits,first_moment_crossover=(bits+namebits)/math.log2(83/27),target=250,clock='Each body starts phase0; at t49 reset to (49-ALIGN[b]+offset[b])modP; after every emitted letter a advance s[a]modP.',fixed_slice='P13,k0,u1,e5,all body offsets0; public W body charts retained.',counting='Paid-key union first moment |K|*(27/83)^n only; neither a median prediction nor an alias-free family count.')
def config_af():
 cfg=read(ROOT/'results/phasewide_1176_20261107/W_MODEL1176.json');cfg=cfg|dict(family='AF',ranks=list(range(16)),shifts=list(range(83)),shift_mode='shared',steps=[1]);cfg['mechanical_schedules']*=83
 cfg['mechanical_paid_bits']=math.log2(cfg['mechanical_schedules']);cfg['total_paid_bits']=cfg['mechanical_paid_bits']+cfg['naming_paid_bits'];cfg['first_moment_crossover']=cfg['total_paid_bits']/math.log2(83/27)
 cfg.update(source_sites='u*(a+1)^e+c mod83; one sharedc',rank='Raw k0..15; sharedc gives exact rank/shift quotient k0..5',counting_first_death_estimate=cfg['first_moment_crossover'])
 return cfg

def legal(cfg,key):
 return key['period'] in cfg['periods'] and key['rank'] in cfg['ranks'] and key['multiplier'] in cfg['multipliers'] and key['power'] in cfg['powers'] and len(key['offsets'])==9 and all(v in cfg['body_offsets'][b] for b,v in enumerate(key['offsets'])) and (len(key.get('steps',[]))==27 and all(v in cfg['steps'] for v in key['steps']) if cfg['family']=='LP' else key['shift'] in cfg['shifts'])
def draw(seed,cfg):
 r=random.Random(seed);key=dict(period=r.choice(cfg['periods']),rank=r.choice(cfg['ranks']),multiplier=r.choice(cfg['multipliers']),power=r.choice(cfg['powers']),offsets=[r.choice(v) for v in cfg['body_offsets']])
 if cfg['family']=='LP':key['steps']=[r.choice(cfg['steps']) for _ in range(27)]
 else:key['shift']=r.choice(cfg['shifts'])
 return key
@lru_cache(None)
def tab(P,k,u,e,c,b,post,j):
 p=permutation('PROUHET13',(j+P*k)%13,(j+P*k)//13);C=chart(b)
 return tuple(C[p[(u*pow(a+1,e,83)+c)%83]] if post else p[(u*pow(a+1,e,83)+c)%83] for a in range(27))
def encode(cfg,key,sigma,pt):
 assert legal(cfg,key) and sorted(sigma)==list(range(83));out=[]
 for b,row in enumerate(pt):
  phase=0;rr=[]
  for t,a in enumerate(row):
   if t==49:phase=(49-ALIGN[b]+key['offsets'][b])%key['period']
   j=phase if cfg['family']=='LP' else (t if t<49 else t-ALIGN[b]+key['offsets'][b])%key['period']
   z=tab(key['period'],key['rank'],key['multiplier'],key['power'],key.get('shift',0),b,t>=49,j)[a];rr.append(sigma[z]);phase=(phase+(key['steps'][a] if cfg['family']=='LP' else 1))%key['period']
  out.append(rr)
 return out

def replay(cfg,key,sigma,pt):
 # Independent literal rank, chart and clock arithmetic; no table/encode call.
 assert legal(cfg,key) and sorted(sigma)==list(range(83));out=[]
 for b,row in enumerate(pt):
  j=0;rr=[]
  for t,a in enumerate(row):
   assert 0<=a<27
   if cfg['family']=='AF':j=(t if t<49 else t-ALIGN[b]+key['offsets'][b])%key['period']
   elif t==49:j=(49-ALIGN[b]+key['offsets'][b])%key['period']
   h=j+key['period']*key['rank'];site=(key['multiplier']*pow(a+1,key['power'],83)+key.get('shift',0))%83;c=(7*h+5)%83;r=1+h%6;z=(site+c)%83
   score=(sum(map(int,bin(z)[2:]))%r,z);rank=sum((sum(map(int,bin((x+c)%83)[2:]))%r,(x+c)%83)<score for x in range(83))
   if t>=49 and b:
    e=2*b+1
    while math.gcd(e,82)!=1:e+=1
    rank=(pow((rank+3*b)%83,e,83)+b*b)%83
   rr.append(sigma[rank])
   if cfg['family']=='LP':j=(j+key['steps'][a])%key['period']
  out.append(rr)
 return out

def crib_for(rung,answer):
 if rung=='R':return []
 pt=answer['plaintext'];ct=answer['ciphertext'];return [[a if t<24 and (rung in ('C24','NH24') or rung=='C12' and t<12 or rung=='M24' and len({body[t] for body in ct})==1) else -1 for t,a in enumerate(row)] for row in pt]
