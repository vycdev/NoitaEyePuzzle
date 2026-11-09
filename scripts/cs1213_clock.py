"""One-switch suffix detent laws on the pinned A27 AF puzzle host."""
from cs1213_models import *
from cs1213_models import designs as inherited_designs
ROWS1213=[
 ('COPY_ENTRY_STEP',1,'Advance detent once at the copied34-cell core entry.',False),
 ('SEVEN_AFTER_ENTRY',2,'Advance detent once seven cells after the copied-core entry.',False),
 ('OPEN_COUNT_ENTRY',3,'Advance once at core entry plus the frozen opening vowel count.',True),
 ('OPEN_COMPLEMENT_ENTRY',4,'Advance once at core entry plus the complement of the opening count.',True),
 ('PERIOD_RESIDUE_ENTRY',5,'Advance once at core entry plus period modulo seven.',True),
 ('OPEN_PARITY_ENTRY',6,'Advance once at core entry plus seven times opening-count parity.',True),
 ('OPEN_TRIANGULAR_ENTRY',7,'Advance once at core entry plus the triangular opening count.',True),
 ('OPEN_SQUARE_ENTRY',8,'Advance once at core entry plus squared opening count modulo seventeen.',True)]

def switch(cfg,b,v,P):
 i=cfg['detent_law'];q={1:0,2:7,3:v,4:6-v,5:P%7,6:7*(v%2),7:v*(v+1)//2,8:v*v%17}[i]
 return ALIGN[b]+q

def active(cfg,b,t,v,P):return (v+int(t>=49 and t>=switch(cfg,b,v,P)))%7

def designs():
 base=inherited_designs(2)[0];out=[]
 for name,i,description,new in ROWS1213:
  d=json.loads(json.dumps(base));d.update(name=name,detent_law=i,description=description,exact_new=new,added_mechanical_bits=0,changed_sublock='Post49 detent constancy only: one public switch v -> (v+1)mod7. Public rank permutations, body charts, ALIGN, offsets,2*v multiplier,A27,AFsite menus and first49 unchanged.',prefix_law='PFXCOUNT7 unchanged: emit then update first24 vowel count mod7; freeze thereafter.',public_switch_rule=description,warp_id=0)
  out.append(d)
 return out

def encode(cfg,key,sigma,pt):
 legal(cfg,key,sigma);sites=[(key['multiplier']*pow(a+1,key['power'],83)+key['shift'])%83 for a in range(27)];out=[]
 for b,row in enumerate(pt):
  v=0;rr=[]
  for t,a in enumerate(row):
   w=active(cfg,b,t,v,key['period']);base=t if t<49 else t-ALIGN[b]+key['offsets'][b];h=(base+2*w)%key['period']+key['period']*key['rank'];g=rankperm(h)[sites[a]];rr.append(sigma[chart(b)[g]if t>=49 else g])
   if t<24:v=(v+(a in(0,4,8,14,20,24)))%7
  out.append(rr)
 return out

def replay(cfg,key,sigma,pt):
 # Literal physical ranks and closed prefix sums, no state or emission LUT.
 legal(cfg,key,sigma);out=[]
 for b,row in enumerate(pt):
  rr=[]
  for t,a in enumerate(row):
   v=sum(x in(0,4,8,14,20,24)for x in row[:min(t,24)])%7;i=cfg['detent_law']
   delta=0 if i==1 else 7 if i==2 else v if i==3 else 6-v if i==4 else key['period']%7 if i==5 else 7*(v%2)if i==6 else v*(v+1)//2 if i==7 else v*v%17
   w=(v+(t>=49 and t>=ALIGN[b]+delta))%7;coord=t if t<49 else t-ALIGN[b]+key['offsets'][b];h=(coord+2*w)%key['period']+key['period']*key['rank'];x=(key['multiplier']*pow(a+1,key['power'],83)+key['shift'])%83;z=(x+7*h+5)%83;score=(z.bit_count()%(1+h%6),z);g=sum((((y+7*h+5)%83).bit_count()%(1+h%6),(y+7*h+5)%83)<score for y in range(83))
   if t>=49 and b:
    e=2*b+1
    while math.gcd(e,82)!=1:e+=1
    g=(pow((g+3*b)%83,e,83)+b*b)%83
   rr.append(sigma[g])
  out.append(rr)
 return out

def before(cfg,s,b,t):return s

def advance(cfg,s,a,t):return(s+(a in(0,4,8,14,20,24)))%7 if t<24 else s

def valid(o,cfg,ct):
 assert list(map(len,o['plaintext']))==list(map(len,ct));k=resultkey(o);assert replay(cfg,k,o['sigma'],o['plaintext'])==ct;assert encode(cfg,k,o['sigma'],o['plaintext'])==ct;return True

def grade(o,cfg,answer,cap=1800):
 if o['status']!='SAT':return dict(status=o['status'],correct=None,gate_success=False,seconds=o.get('seconds'))
 valid(o,cfg,answer['ciphertext']);assert replay(cfg,answer['key'],answer['sigma'],answer['plaintext'])==answer['ciphertext'];n=sum(map(len,answer['plaintext']));correct=sum(a==b for a,b in zip(sum(o['plaintext'],[]),sum(answer['plaintext'],[])));timely=o['seconds']<=cap
 return dict(status='SAT',correct=correct,total=n,residuals=n-correct,equivalence_certified=True,exact_reencryption=True,within_cap=timely,gate_success=correct>=1007 and timely,seconds=o['seconds'])
