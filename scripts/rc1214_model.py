"""Six natural suffix charts, replacing only the fixed body-chart lock."""
from rc1214_common import *
FROZEN_SITE=site
VARIANTS=[('BODY_SCALE',1,'Multiply each nonzero suffix body site by its one-based body index.'),('BODY_SQUARE_SCALE',2,'Multiply each nonzero suffix body site by the square of its one-based index.'),('BODY_ODD_POWER',3,'Raise each suffix site to the body-indexed bijective odd power.'),('BODY_SCALE_POWER',4,'Apply the body-indexed odd power, then multiply by the one-based index.'),('BODY_CENTERED_INVERSE',5,'Translate by the body index, invert with zero fixed, and subtract the inverse of the body index.'),('COMMON_ID',6,'Use the same identity chart in every suffix body, as a simpler baseline.')]
def chart(v,b,x):
 if not b:return x
 if v==0:
  e=2*b+1
  while math.gcd(e,82)!=1:e+=1
  return (pow((x+3*b)%83,e,83)+b*b)%83
 if v==6:return x
 if v==1:return (b+1)*x%83
 if v==2:return (b+1)**2*x%83
 if v==5:return (pow((x+b)%83,81,83)-pow(b,81,83))%83
 e=2*b+1
 while math.gcd(e,82)!=1:e+=1
 return (1 if v==3 else b+1)*pow(x,e,83)%83

def cfg(name):
 d=config('CARRY');n=next(x for x in VARIANTS if x[0]==name);d.update(clock='phase=(base+tau[previous plaintext letter])modP; carry previous letter across bodies; BOS0 only at the first body',variant=name,chart_id=n[1],changed_lock='fixed post49 body chart',extra_mechanical_bits=0,description=n[2]);return d
@lru_cache(None)
def table(v,b,h):
 base=rankmap(1+h%6)
 return tuple(chart(v,b,base[(x+7*h+5)%83])for x in range(83))
def site(c,k,b,t,a,prev):
 n=t if t<49 else t-ALIGN[b]+k['offsets'][b];h=(n+(0 if prev is None else k['tau'][prev]))%k['period']+k['period']*k['rank'];x=(k['multiplier']*pow(a+1,k['power'],83)+k['shift'])%83
 return table(c.get('chart_id',0)if t>=49 else 0,b if t>=49 else 0,h)[x]
def encode(c,k,s,pt):
 assert legal(c,k,s);assert len(pt)==9 and list(map(len,pt))==L;out=[];prev=None
 for b,row in enumerate(pt):
  rr=[]
  for t,a in enumerate(row):
   assert type(a)is int and 0<=a<27;rr.append(s[site(c,k,b,t,a,prev)]);prev=a
  out.append(rr)
 return out

def replay(c,k,s,pt):
 # Independent physical rank counting, no encoder/table/rankmap imports.
 assert legal(c,k,s);assert len(pt)==9 and list(map(len,pt))==L;out=[];prev=None
 for b,row in enumerate(pt):
  rr=[]
  for t,a in enumerate(row):
   assert type(a)is int and 0<=a<27
   n=t if t<49 else t-ALIGN[b]+k['offsets'][b];h=(n+(0 if prev is None else k['tau'][prev]))%k['period']+k['period']*k['rank'];x=(k['multiplier']*pow(a+1,k['power'],83)+k['shift']+7*h+5)%83
   order=sorted(range(83),key=lambda z:(z.bit_count()%(1+h%6),z));q=order.index(x)
   if t>=49 and b:
    v=c.get('chart_id',0)
    if v==0:
     e=2*b+1
     while math.gcd(e,82)!=1:e+=1
     q=(pow((q+3*b)%83,e,83)+b*b)%83
    elif v==1:q=(b+1)*q%83
    elif v==2:q=((b+1)*(b+1)*q)%83
    elif v==5:
     y=(q+b)%83;left=0 if y==0 else next(z for z in range(1,83)if y*z%83==1);right=next(z for z in range(1,83)if b*z%83==1);q=(left-right)%83
    elif v in(3,4):
     ex=2*b+1
     while math.gcd(ex,82)!=1:ex+=1
     val=1
     for _ in range(ex):val=val*q%83
     q=((1 if v==3 else b+1)*val)%83
   rr.append(s[q]);prev=a
  out.append(rr)
 return out

def source_setup():
 source=(ROOT/'scripts/rg1199_sources.py').read_text().replace("R/'SOURCES1199.json'","R/'SOURCES1214.json'")
 nodes=[n for n in ast.parse(source).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in {'Corpus','source_packet'}]
 exec(compile(ast.Module(body=nodes,type_ignores=[]),'owned_frozen1199_source','exec'),globals())

def separation(c):
 # For b5,b6 the old chart images never coincide at one common raw site.
 pairs=[[chart(0,5,x),chart(0,6,x)]for x in range(83)];assert all(a!=b for a,b in pairs)
 # All nine constant-letter bodies give identical incoming letter at these cells.
 k,s=draw(c,1214100000);k.update(period=13,rank=0,multiplier=1,power=1,shift=70,offsets=[0]*9,tau=[0]*27);s=list(range(83));pt=[[0]*n for n in L];ct=encode(c,k,s,pt);cells=[[5,ALIGN[5]+1],[6,ALIGN[6]+1]];assert ct[5][cells[0][1]]==ct[6][cells[1][1]]
 assert replay(c,k,s,pt)==ct
 return dict(status='SEPARATING_WITNESS',cells=cells,candidate_equal=True,old_all83_chart_pairs_unequal=True,old_pair_digest=hashlib.sha256(json.dumps(pairs).encode()).hexdigest(),witness_key=k,sigma=s,plaintext_rule='Every cell letter0; arbitrary common constant letter would work.',against=['Frozen CARRY host, all legal AF/tau/naming keys','All14 frozen1211 warps, all legal AF/tau/naming keys'],proof='At aligned n=1 in bodies5 and6, body offsets are fixed0. A constant named plaintext gives equal previous letters in CARRY, or equal prefix-latched contexts in every1211warp. Hence both old raw sites are equal for every old key and every warp, but chart5(x)!=chart6(x) for all83x; a bijective common glyph naming preserves inequality. The exhibited candidate raw site is0, fixed by every proposed chart; it emits equality at both sites. Thus this complete named encoder-function witness is outside every cited old model; ciphertext languages with different plaintexts can overlap.',extra_mechanical_bits=0)
