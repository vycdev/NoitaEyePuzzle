"""Literal text-dependent clock menu, fixed before paired column experiments."""
from m105_1200_common import *
from functools import lru_cache
PERSONAS=['fission-track thermochronology counter','harpsichord jack regulator','Labanotation dance archivist','lace pillow pin setter','dry-stone arch surveyor','peatland testate-amoeba census technician']
def designs():
 vowel=lambda a:2 if a==26 else int(ABC[a]not in 'aeiou')
 articulatory=lambda a:4 if a==26 else next((i for i,s in enumerate(['aeiou','bpwmf','tdsznlr','ckgqh jvxy'])if ABC[a]in s),3)
 keyboard=lambda a:3 if a==26 else next(i for i,s in enumerate(['qwertyuiop','asdfghjkl','zxcvbnm'])if ABC[a]in s)
 rows=[('PARITY7',[a%2 for a in range(27)],[0,7],0,False,'Binary parity predecessor, seven-phase detent'),
       ('RESIDUE8',[a%3 for a in range(27)],[0,8],0,False,'Three predecessor residue classes, eight-phase detent'),
       ('MIRROR9',[min(a,26-a)//2 for a in range(27)],[0,4,9],0,False,'Seven reflection-paired predecessor bins with asymmetric detents'),
       ('VOWEL11',[vowel(a)for a in range(27)],[0,6,11],0,False,'Vowel, consonant and space predecessor classes'),
       ('ARTIC10',[articulatory(a)for a in range(27)],[0,3,10],0,False,'Five articulatory predecessor classes'),
       ('KEYROW12',[keyboard(a)for a in range(27)],[0,5,12],0,False,'Keyboard-row predecessor classes plus space'),
       ('LETTER049',list(range(27)),[0,4,9],0,False,'Per-letter memory with nonuniform three-detent table'),
       ('LETTER07',list(range(27)),[0,7],0,False,'Per-letter memory with seven-phase binary detent'),
       ('RESET11_7',list(range(27)),[0,7],11,False,'Per-letter memory suppressed at public multiples of eleven'),
       ('RESET17_8',[a%3 for a in range(27)],[0,8],17,False,'Residue memory suppressed at public multiples of seventeen'),
       ('RESET7_9',list(range(27)),[0,9],7,False,'Per-letter memory suppressed at public multiples of seven'),
       ('EDGE49_10',list(range(27)),[0,5,10],0,True,'Per-letter memory suppressed at the public chart boundary49')]
 base=read(ROOT/'results/letterphase_1180_20261107/DECODER_FREEZE1180.json')['model']
 out=[]
 for i,(name,groups,steps,reset,boundary,description)in enumerate(rows):
  cfg={k:base[k]for k in ['periods','ranks','multipliers','powers','shifts','body_offsets']}
  count=len(set(groups));bits=base['total_paid_bits']+count*math.log2(len(steps))
  cfg.update(name=name,groups=groups,steps=steps,r=len(steps),reset_interval=reset,reset49=boundary,total_paid_bits=bits,counting_horizon=bits/math.log2(83/27),memory_paid_bits=count*math.log2(len(steps)),group_count=count,persona=PERSONAS[i//2],description=description)
  out.append(cfg)
 return out
@lru_cache(None)
def rankperm(h):
 order=sorted(range(83),key=lambda x:(((x+7*h+5)%83).bit_count()%(1+h%6),(x+7*h+5)%83))
 inv=[0]*83
 for r,x in enumerate(order):inv[x]=r
 return inv
def inactive(cfg,t):return t==0 or bool(cfg['reset_interval']and t%cfg['reset_interval']==0)or bool(cfg['reset49']and t==49)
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
   h=(base+v)%key['period']+key['period']*key['rank'];g=rankperm(h)[sites[a]]
   if t>=49:g=chart(b)[g]
   out.append(sigma[g])
  rows.append(out)
 return rows
def replay(cfg,key,sigma,pt):
 # Independent literal rank counting, not the cached sorted permutation.
 legal(cfg,key,sigma);rows=[]
 for b,row in enumerate(pt):
  out=[]
  for t,a in enumerate(row):
   base=t if t<49 else t-ALIGN[b]+key['offsets'][b]
   active=t!=0 and (not cfg['reset_interval']or t%cfg['reset_interval']!=0)and not(cfg['reset49']and t==49)
   phase=(base+(cfg['steps'][key['tau'][row[t-1]]]if active else 0))%key['period'];h=phase+key['period']*key['rank']
   site=(key['multiplier']*pow(a+1,key['power'],83)+key['shift'])%83;z=(site+7*h+5)%83;score=(z.bit_count()%(1+h%6),z)
   g=sum((((y+7*h+5)%83).bit_count()%(1+h%6),(y+7*h+5)%83)<score for y in range(83))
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
