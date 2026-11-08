"""New post49 clock coordinates on the fixed AF/Prouhet puzzle host."""
from m107_1211_models import *
from m107_1211_models import designs as inherited_designs
PERSONAS1211=['sediment varve chronologist','stellar occultation timekeeper','ceramic kiln thermocouple analyst','quasicrystal tiling surveyor','radar pulse stagger designer','hydrological rating curve calibrator','mechanical escapement metrologist']
ROWS1211=[('PRIME_BEAT',True,'Prime-threshold counting clock'),('SQUARE_BEAT',True,'Square-threshold counting clock'),('FIBONACCI_BEAT',True,'Fibonacci-threshold counting clock'),('TERNARY_FOLD',True,'Ternary digit-sum clock fold'),('GRAY_FOLD',False,'Gray-code residue clock fold'),('BINARY_RUN',True,'Binary run-boundary clock fold'),('ZECKENDORF_BEAT',True,'Greedy Fibonacci digit-weight clock fold'),('LATTICE_DISK',True,'Quarter-disk integer-lattice counting clock'),('STAIR7',False,'Every seventh post-alignment cell adds a phase'),('STAIR11',False,'Every eleventh post-alignment cell adds a phase'),('TWO_RATE',False,'Sum of fifth- and seventeenth-cell staircases'),('QUADRATIC_STAIR',False,'Squared coordinate plus seven-cell staircase'),('CUBIC_STAIR',False,'Cubed coordinate plus eleven-cell staircase'),('TRIANGULAR_STAIR',False,'Triangular number of seven-cell blocks')]

def primecount(z):return sum(n>=2 and all(n%d for d in range(2,math.isqrt(n)+1))for n in range(z+1))
def fibs(z):
 a,b=1,2;out=[]
 while a<=z:out.append(a);a,b=b,a+b
 return out

def fibweight(z):
 n=0
 for f in fibs(z)[::-1]:
  if z>=f:z-=f;n+=1
 return n

def digitsum(z,base):
 n=0
 while z:n+=z%base;z//=base
 return n

def runs(z):
 s=bin(z)[2:];return sum(a!=b for a,b in zip(s,s[1:]))
@lru_cache(None)
def warp(name,n):
 # Shift makes the entire declared coordinate range nonnegative; subtraction
 # fixes warp(0)=0. The formula covers every integer n>=-32, not just a packet.
 assert n>=-32;z=n+32
 if name=='LATTICE_DISK':
  def count(q):return sum(math.isqrt(q-i*i)+1 for i in range(math.isqrt(q)+1))
  return n+count(z)-count(32)
 if name=='PRIME_BEAT':return n+primecount(z)-primecount(32)
 if name=='SQUARE_BEAT':return n+math.isqrt(z)-math.isqrt(32)
 if name=='FIBONACCI_BEAT':return n+len(fibs(z))-len(fibs(32))
 if name=='TERNARY_FOLD':return n+digitsum(z,3)-digitsum(32,3)
 if name=='GRAY_FOLD':return n+((z^(z>>1))%7)-((32^(32>>1))%7)
 if name=='BINARY_RUN':return n+runs(z)-runs(32)
 if name=='ZECKENDORF_BEAT':return n+fibweight(z)-fibweight(32)
 if name=='STAIR7':return n+n//7
 if name=='STAIR11':return n+n//11
 if name=='TWO_RATE':return n+n//5+n//17
 if name=='QUADRATIC_STAIR':return n*n+n//7
 if name=='CUBIC_STAIR':return n*n*n+n//11
 if name=='TRIANGULAR_STAIR':q=n//7;return n+q*(q+1)//2
 raise ValueError(name)

def designs():
 base=inherited_designs(2)[0];out=[]
 for i,(name,new,desc)in enumerate(ROWS1211):
  d=json.loads(json.dumps(base));d.update(name=name,description=desc,exact_new=new,persona=PERSONAS1211[min(i//2,6)],warp_id=i+1,warp_table=[warp(name,n)for n in range(-32,257)],warp_min=-32,changed_core_component='post49 chart/phase constraints: replace linear t-ALIGN by the declared nonlinear public coordinate',prefix_law='Frozen first24 vowel count mod7; steps2*count, unchanged from PFXCOUNT7',new2020_bar_pass=True);out.append(d)
 return out

def encode(cfg,key,sigma,pt):
 legal(cfg,key,sigma);sites=[(key['multiplier']*pow(a+1,key['power'],83)+key['shift'])%83 for a in range(27)];out=[]
 for b,row in enumerate(pt):
  count=0;rr=[]
  for t,a in enumerate(row):
   assert 0<=a<27
   off=2*count;coord=t if t<49 else warp(cfg['name'],t-ALIGN[b])+key['offsets'][b];h=(coord+off)%key['period']+key['period']*key['rank'];g=rankperm(h)[sites[a]];rr.append(sigma[chart(b)[g]if t>=49 else g])
   if t<24:count=(count+(a in(0,4,8,14,20,24)))%7
  out.append(rr)
 return out

def replay(cfg,key,sigma,pt):
 # Physical rank counting, with a direct prefix sum; no DFA or rank LUT.
 legal(cfg,key,sigma);out=[]
 for b,row in enumerate(pt):
  rr=[]
  for t,a in enumerate(row):
   off=2*(sum(x in(0,4,8,14,20,24)for x in row[:min(t,24)])%7);coord=t if t<49 else cfg['warp_table'][t-ALIGN[b]-cfg['warp_min']]+key['offsets'][b];h=(coord+off)%key['period']+key['period']*key['rank'];x=(key['multiplier']*pow(a+1,key['power'],83)+key['shift'])%83;z=(x+7*h+5)%83;score=(z.bit_count()%(1+h%6),z);g=sum((((y+7*h+5)%83).bit_count()%(1+h%6),(y+7*h+5)%83)<score for y in range(83))
   if t>=49 and b:
    e=2*b+1
    while math.gcd(e,82)!=1:e+=1
    g=(pow((g+3*b)%83,e,83)+b*b)%83
   rr.append(sigma[g])
  out.append(rr)
 return out

def before(cfg,s,b,t):return s

def advance(cfg,s,a,t):return (s+(a in(0,4,8,14,20,24)))%7 if t<24 else s

def valid(o,cfg,ct):
 assert list(map(len,o['plaintext']))==list(map(len,ct));k=resultkey(o);assert replay(cfg,k,o['sigma'],o['plaintext'])==ct;assert encode(cfg,k,o['sigma'],o['plaintext'])==ct;return True

def grade(o,cfg,answer,cap=1800):
 if o['status']!='SAT':return dict(status=o['status'],correct=None,gate_success=False,seconds=o.get('seconds'))
 valid(o,cfg,answer['ciphertext']);assert replay(cfg,answer['key'],answer['sigma'],answer['plaintext'])==answer['ciphertext'];correct=sum(a==b for a,b in zip(sum(o['plaintext'],[]),sum(answer['plaintext'],[])));timely=o['seconds']<=cap
 return dict(status='SAT',correct=correct,total=1027,residuals=1027-correct,equivalence_certified=True,exact_reencryption=True,within_cap=timely,gate_success=correct>=1007 and timely,seconds=o['seconds'])
