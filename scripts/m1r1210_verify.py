"""Small literal physical verifier, independent of every search encoder."""
from m1r1210_common import *
def legal(cfg,k,s):
 assert sorted(s)==list(range(83))
 for x,y in [('period','periods'),('rank','ranks'),('multiplier','multipliers'),('power','powers'),('shift','shifts')]:assert k[x]in cfg[y]
 assert len(k['offsets'])==len(cfg['body_offsets']) and all(o in d for o,d in zip(k['offsets'],cfg['body_offsets']))
 assert len(k['tau'])==27 and all(type(t)is int and t in range(cfg.get('r',3))for t in k['tau'])
 if 'groups'in cfg:
  assert all(k['tau'][a]==k['tau'][b]for a in range(27)for b in range(a)if cfg['groups'][a]==cfg['groups'][b])
def score(base,h,x):
 if base=='COSTAS19':return (pow(3,(x+(7*h+3)%88)%88,89),x)
 if base=='BEATTY17':return (((2*x+1)*(1+(13*h+29)%166))%167,x)
 if base=='STERN17':
  a=b=1
  for bit in bin(x+1)[3:]:
   if bit=='0':b+=a
   else:a+=b
  return ((a+(1+(11*h+7)%96)*b)%97,b,a,x)
 z=(x+7*h+5)%83;return (z.bit_count()%(1+h%6),z)
def encrypt(cfg,k,s,pt,rtl=False):
 legal(cfg,k,s);out=[]
 for b,physical in enumerate(pt):
  row=physical[::-1]if rtl else physical;rr=[]
  for t,a in enumerate(row):
   assert type(a)is int and 0<=a<27
   active=t>0 and not(cfg.get('reset49',False)and t==49)and not(cfg.get('reset_interval',0)and t%cfg['reset_interval']==0)
   steps=cfg['steps']if 'groups'in cfg else list(range(cfg.get('r',3)))
   v=steps[k['tau'][row[t-1]]]if active else 0
   h=((t if t<49 else t-ALIGN[b]+k['offsets'][b])+v)%k['period']+k['period']*k['rank']
   x=(k['multiplier']*pow(a+1,k['power'],83)+k['shift'])%83;sc=score(cfg.get('base_name','PROUHET13'),h,x)
   g=sum(score(cfg.get('base_name','PROUHET13'),h,y)<sc for y in range(83))
   if t>=49 and b:
    e=2*b+1
    while math.gcd(e,82)!=1:e+=1
    g=(pow((g+3*b)%83,e,83)+b*b)%83
   rr.append(s[g])
  out.append(rr[::-1]if rtl else rr)
 return out
def key(o):return o['key']|dict(tau=o.get('tau',o['key'].get('tau')))
def verify(o,cfg,ct,rtl=False):
 assert list(map(len,o['plaintext']))==list(map(len,ct));assert encrypt(cfg,key(o),o['sigma'],o['plaintext'],rtl)==ct
 return sum(map(len,ct))
