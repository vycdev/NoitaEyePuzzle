"""Eight complete finite public-clock puzzle designs; unary Eye work only."""
from m89_1103_science import *

PROPOSALS=[
 ('MIRROR49','bathymetric contour engraver','NEW','Reflect the running public clock at49: q=t before49 and q=98-t afterward; add the post-fork phase. Static quadratic-complement cycles follow.'),
 ('MINUS2','bathymetric contour engraver','EXTENSION','Insert zero or minus two ticks after the fork. The insertion step is+1 or-1; a minimum-gap3bank forbids adjacent doubles. Otherwise1094latechart.'),
 ('COMPLEMENT_REFLECT','microfiche indexing clerk','NEW','At49fix the occupied bank; map complement rank r to (7*b+key-r)mod56 in the quadratic order. This is an involution rather than a complement rotation.'),
 ('CUBIC_ROUTE','microfiche indexing clerk','EXTENSION','Replace the quadratic complement sort by ((x^3+(b+1)*x)mod83,x), then rotate7*b+1. Other clocks and phases as binarypostfork.'),
 ('RANK_FEISTEL','pneumatic pipe-organ voicer','NEW','On the56complement ranks write r=8L+R with L<7,R<8. Do two rounds L=(L+R^2+b+key)mod7, R=(R+L^2+b+1)mod8. Fix occupied sites. This is a bijective unequal-radix shear chart.'),
 ('CLOSEGAP','pneumatic pipe-organ voicer','EXTENSION','Use one of the162lag60-admitting 3/4gap banks with binarypostfork phases and the ordinary1094tailchart.'),
 ('STRIP_TRANSPOSE','ice-core thin-section preparator','NEW','On complement ranks use the rectangular transposition r -> 8*(r mod7)+floor(r/7), composed1+b mod5times; fix occupied sites. Binarypostfork clocks.'),
 ('WRAP83_TWIST','ice-core thin-section preparator','EXTENSION','Ordinary postfork clock and latechart; at83compose a second quadratic complement cycle fixing the occupied bank at83. This changes the public chart after one full ring turn.')]

def member(fam,key):
 pair=(0,1+((key//4)%6));gaps=[3+int(a in pair) for a in range(27)];bank=[sum(gaps[:a]) for a in range(27)]
 return dict(name=f'{fam}_{key:02d}',family=fam,key=key,n=83,A=27,bank=bank)

@lru_cache(None)
def tables(fam,key):
 m=member(fam,key);B=m['bank'];out=[]
 for b,length in enumerate(L):
  bit=(key>>((b-1)%4))&1 if b else 0;phase=(81 if bit else 0) if fam=='MINUS2' else bit
  def q(t):return ((98-t if fam=='MIRROR49' and t>=49 else t)+(phase if t>=SWITCH[b] else 0))%83
  first={(a+q(49))%83 for a in B};route=sorted(set(range(83))-first,key=lambda x:(((x*x*x if fam=='CUBIC_ROUTE' else x*x)+(b+1)*x)%83,x));chart=list(range(83))
  for r,x in enumerate(route):
   z=(r+7*b+1)%56
   if fam=='COMPLEMENT_REFLECT':z=(7*b+key-r)%56
   elif fam=='RANK_FEISTEL':
    left,right=divmod(r,8)
    for _ in range(2):left=(left+right*right+b+key)%7;right=(right+left*left+b+1)%8
    z=8*left+right
   elif fam=='STRIP_TRANSPOSE':
    z=r
    for _ in range(1+b%5):z=8*(z%7)+z//7
   if b:chart[x]=route[z]
  assert sorted(chart)==list(range(83))
  fixed83={chart[(a+q(83))%83] for a in B};second=list(range(83));rest=sorted(set(range(83))-fixed83,key=lambda x:((x*x+11*(b+1)*x)%83,x))
  if b:
   for r,x in enumerate(rest):second[x]=rest[(r+5*b+3)%56]
  body=[]
  for t in range(length):
   xs=[(a+q(t))%83 for a in B]
   if t>=49:xs=[chart[x] for x in xs]
   if fam=='WRAP83_TWIST' and t>=83:xs=[second[x] for x in xs]
   body.append(tuple(xs))
  assert all(len(set(x))==27 for x in body)
  assert all(not set(x)&set(y) for x,y in zip(body,body[1:])),(fam,key,b)
  out.append(tuple(body))
 return tuple(out)

def sites(m,b,t):return tables(m['family'],m['key'])[b][t]
def encode(m,pt,naming):return [[naming[sites(m,b,t)[a]] for t,a in enumerate(row)] for b,row in enumerate(pt)]

def screen_facts(T):
 a=set(T[4][30])&set(T[2][31]);z=set(T[4][66])&set(T[4][126]);w=next(((x,y) for x in sorted(a) for y in sorted(z) if x!=y),None)
 return dict(F_sites=sorted(a),F2_sites=sorted(z),admits_F=bool(a),admits_F2=bool(z),joint_injective_witness=list(w) if w else None,pass_=w is not None)

def prepare():
 clock('stage3_before');price=read(R/'INVERSION_PRICE1103.json');assert price['status']=='INVERSION_FAIL','Use full Stage2cores if inversion passed'
 ledger=(ROOT/'notes/IDEAS.md').read_text();mapdata=read(ROOT/'data/research-map.json');audit=[]
 for fam,persona,novel,rule in PROPOSALS:
  assert persona.lower() not in ledger.lower(),persona
  audit.append(dict(family=fam,persona=persona,novelty=novel,exact_name_prior_rows=[line[:500] for line in ledger.splitlines() if fam.lower() in line.lower()],nearest='1102postfork phases /1098chart routes /1100common-clock barrier. Public-clock and arbitrary-body-chart ideas are prior; NEW means the concrete chart operator or reflected-time family, not the broad category.',rule=rule))
 write(R/'PROPOSALS1103.json',dict(before_screens=True,personas=sorted({p[1] for p in PROPOSALS}),proposal_count=8,new_count=4,proposals=audit,member_count_each=16,keys='All integers0..15. Two long gaps at0 and1+floor(key/4)mod6. Body0phase0; bodies1..8use repeating four key bits afterSWITCH. ExceptMINUS2 the extra tick is0/1. SourceA27orderisascendingbank, one free shared glyph naming.',facts_known='F,E3[30]=E2[31]=22; F2,E3[66]=E3[126]=1; sharedforks2/5/9/20/24,49mask,83labels,nodoubles,flatness,18copiedpassage controls and1085transport.',decode_test='Exact fullmember-hidden union of free-naming matching classes, unchangedSELECTOR1076oncompleteunions; two exposed prices; then a newfourplant/fourstrictnull gate and soleEye naming sweep onlyif>=3/4ownerpasses. AtmostthreeEye-unary-openfamilieskept andatmosttwogated.',ledger=pin(ROOT/'notes/IDEAS.md'),research_map=pin(ROOT/'data/research-map.json'),novelty_qualification='Focused exact-rule comparison; no claim to new general mathematics or previously unknown public-clock/body-chart category. Personas were generated locally, not parallel workers.'))
 checkpoint('stage3 freeze eight persona families before synthetic screens')
 exposed=[read(G/f'controls/fresh{i}.json') for i in [0,1]];rows=[];kept=[];digests=set()
 for fam,persona,novel,rule in PROPOSALS:
  counts=collections.Counter()
  for key in range(16):
   m=member(fam,key);T=tables(fam,key);cts=[encode(m,c['plaintext'],c['naming']) for c in exposed];inv=[invariant_facts(ct,0) for ct in cts];row=dict(member=m,invariants=inv)
   if not all(v['pass'] for v in inv):row['status']='1054_REJECT'
   else:
    f=screen_facts(T);row['facts']=f
    if not f['pass_']:row['status']='F_F2_REJECT'
    else:
     ms=[measures(ct,COPIES)[0] for ct in cts];row['transport']=ms
     if not all(all(v for k,v in transport_facts(x).items() if k in ['copies','non_identity','detected','merged','closures','noncommuting']) for x in ms):row['status']='1085_REJECT'
     else:
      digest=hashlib.sha256(canon(T).encode()).hexdigest()
      if digest in digests:row['status']='DUPLICATE'
      else:digests.add(digest);row['status']='RETAINED';kept.append(dict(member=m,table_sha256=digest))
   counts[row['status']]+=1;rows.append(row)
  clock('stage3_family_screen_complete',family=fam,counts=dict(counts));write(G/'controls/marathon_screen.json',dict(rows=rows,exposed=[pin(G/f'controls/fresh{i}.json') for i in [0,1]]))
 out=G/'marathon_members.json';write(out,kept)
 tablepath=G/'marathon_tables.jsonl'
 with tablepath.open('w') as f:
  for ent in kept:f.write(canon(dict(**ent,table=tables(ent['member']['family'],ent['member']['key'])))+'\n')
 write(R/'MARATHON_FREEZE1103.json',dict(status='FROZEN_BEFORE_EYE',proposals=8,new_proposals=4,candidates=128,retained=len(kept),counts=dict(collections.Counter(r['status'] for r in rows)),by_family={fam:dict(collections.Counter(r['status'] for r in rows if r['member']['family']==fam)) for fam,*_ in PROPOSALS},screen=pin(G/'controls/marathon_screen.json'),members=pin(out),complete_tables=pin(tablepath),script=pin(Path(__file__)),null_law=pin(ROOT/'scripts/m86_1084_nulls.py'),null_seeds=[1103050000+i for i in range(4)],Eye_scope='Unary occupied-site intersections plus injective Hall SAT only. No plaintext, selector or naming enumeration. Every observed occurrence imposed, not just F/F2. Global static chart naming absorbed; observed glyph preimages are unary legality variables only.',stage2='NOT_RUN_INVERSION_FAIL',gate='AtmosttwoofatmostthreeEye-openfamilies, separately frozen; do not half-run if time short.'))
 clock('stage3_freeze_complete',retained=len(kept));checkpoint('stage3 seal screened public rule tables before Eye unary access')

if __name__=='__main__':prepare()
