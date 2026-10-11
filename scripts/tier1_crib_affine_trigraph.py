#!/usr/bin/env python3
"""One fixed affine trigraph83 known-plaintext screen; standard library only."""
from __future__ import annotations
import argparse, collections, copy, datetime, gzip, hashlib, itertools, json, random, re, sys, unicodedata
from pathlib import Path
P = 83
SCHEMA = 'affine_trigraph83_crib_v1'
ORDER = ('east1','west1','east2','west2','east3','west3','east4','west4','east5')
ALIASES = ('E1','W1','E2','W2','E3','W3','E4','W4','E5')
LENGTHS = (99,103,118,102,137,124,119,120,114)
GROUPS = (('A',('east1','west1','east2'),24),('B',('east4','west4','east5'),20))
REGISTRY = 'results/plaintext_alphabets_20261011/ALPHABETS.json'
PREFIXES = 'results/sourced_opening_cribs_20261011/COMPACT_PREFIXES.json'
INSTANCES = 'results/sourced_opening_cribs_20261011/SOURCE_INSTANCES.json'
EYE = 'data/derived/messages.json'
EXPECTED = {
 REGISTRY:'1d3e180b00852c056a314abb6431c407e4e3c6ff82cda9723c124fa0538e80f0',
 PREFIXES:'ae204ee096a17b2f1dd6d189760c31eae837aacc689a95c27aa9c2d198692298',
 INSTANCES:'a68904b326d045bdf49d52f01fd385f085484611e69639c0812fb3837f9d731d',
 EYE:'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'}
META = ('AGENTS.md','notes/SOLVE_GOAL.md','notes/IDEAS.md','data/research-map.json',
 'notes/CRIB_ATTACK_PLAN.md','notes/DECRYPTION_ASSUMPTIONS.md','notes/PLAINTEXT_ALPHABETS.md',
 'notes/SOURCED_OPENING_CRIBS.md',REGISTRY,PREFIXES,INSTANCES,
 'results/sourced_opening_cribs_20261011/INPUTS.json','results/sourced_opening_cribs_20261011/RESULT.json')
SEED = 2026101139
RULE = {
 'equation':'column vectors y=M*x+b modulo83; invertible3x3 M plus three b residues',
 'key_derivation':'complete crib triples only; augmented inconsistency first; consistent rank<4 UNIDENTIFIED; lexicographically earliest four affine-independent complete triples; singular M rejected',
 'framing':'literal c0 metadata; c1 event0/triple phase0; 15 decoded header characters, body starts c16 phase0; same key/reset per original message',
 'final_tail':'for n=3k+r,r=1/2,k>=1: C=F(lastfull X), D=F(z+C[r:]); emit preceding triples+D+C[:r]; inverse V=Finv(D),z=V[:r],C=emittedtail+V[r:],X=Finv(C)',
 'shorts':'empty is empty; lengths1/2 unsupported; no padding,echo,drop or repair',
 'partial_crib':'invert full observed triple separately for every group message and compare known coordinates; consumed positions beyond shared run are actual suffix constraints, not assumed equality',
 'normalization':'SOC unchanged packet strings; GEN exact table NFC-uppercase-NFC-whitespace rule already applied; no new normalization/trimming',
 'success':'substantive coherent uncribbed English/Finnish plus ordinary from-text full and body reencryption; fit/printability/roundtrip alone not SIGNAL',
 'scope':'one deterministic known-plaintext adaptation; all nine already exposed; no no-repeat/isomorph/mod101 or Noita-authoring claim; 0 historical supplied-word-pair credit',
 'menu':'29 ordered P83 inventories x (38 SOC plus8 GEN) x2 groups; no key completion, alphabet fit, offset/frame menu, scorer, null or p-value'}

def raw_sha(raw): return hashlib.sha256(raw).hexdigest()
def pin(path, relative=None):
 raw=Path(path).read_bytes()
 return {'path':relative if relative is not None else str(path),'bytes':len(raw),'sha256':raw_sha(raw)}
def json_read(path): return json.loads(Path(path).read_text(encoding='utf-8-sig'))
def save(path,obj):
 Path(path).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
def gzsave(path,obj):
 raw=(json.dumps(obj,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8')
 with Path(path).open('wb') as f:
  with gzip.GzipFile(filename='',mode='wb',fileobj=f,mtime=0) as z: z.write(raw)

def rref(rows, rhs):
 """Pivot only coefficient columns; RHS never creates coefficient rank."""
 a=[[v%P for v in x+y] for x,y in zip(rows,rhs)]
 width=len(rows[0]) if rows else 4
 outputs=len(rhs[0]) if rhs else 3
 transforms=[[int(i==j) for j in range(len(a))] for i in range(len(a))]
 pivot=[]; lead=0
 for col in range(width):
  q=next((i for i in range(lead,len(a)) if a[i][col]),None)
  if q is None: continue
  a[lead],a[q]=a[q],a[lead]; transforms[lead],transforms[q]=transforms[q],transforms[lead]
  scale=pow(a[lead][col],-1,P)
  a[lead]=[(v*scale)%P for v in a[lead]]
  transforms[lead]=[(v*scale)%P for v in transforms[lead]]
  for i in range(len(a)):
   if i==lead: continue
   factor=a[i][col]
   if factor:
    a[i]=[(v-factor*w)%P for v,w in zip(a[i],a[lead])]
    transforms[i]=[(v-factor*w)%P for v,w in zip(transforms[i],transforms[lead])]
  pivot.append(col); lead+=1
  if lead==len(a): break
 bad=next((i for i,row in enumerate(a) if not any(row[:width]) and any(row[width:])),None)
 witness=None if bad is None else {'reduced_row':a[bad],'original_row_combination':transforms[bad]}
 return {'rank':len(pivot),'inconsistent':bad is not None,'pivots':pivot,'rref':a,'witness':witness}
def rank(rows):
 if not rows:return 0
 return rref(rows,[[0] for _ in rows])['rank']
def inverse(a):
 n=len(a)
 reduced=rref(a,[[int(i==j) for j in range(n)] for i in range(n)])
 if reduced['rank']!=n:return None
 return [row[n:] for row in reduced['rref']]
def mmul(a,b): return [[sum(x*y for x,y in zip(row,col))%P for col in zip(*b)] for row in a]
def det3(a):
 return (a[0][0]*(a[1][1]*a[2][2]-a[1][2]*a[2][1])-a[0][1]*(a[1][0]*a[2][2]-a[1][2]*a[2][0])+a[0][2]*(a[1][0]*a[2][1]-a[1][1]*a[2][0]))%P
def cofactor_inverse(a):
 d=det3(a)
 if not d:return None
 out=[]
 for i in range(3):
  row=[]
  for j in range(3):
   rs=[k for k in range(3) if k!=j]; cs=[k for k in range(3) if k!=i]
   minor=a[rs[0]][cs[0]]*a[rs[1]][cs[1]]-a[rs[0]][cs[1]]*a[rs[1]][cs[0]]
   row.append(((-1)**(i+j)*minor*pow(d,P-2,P))%P)
  out.append(row)
 return out

def affine(x,m,b): return [(sum(a*v for a,v in zip(row,x))+z)%P for row,z in zip(m,b)]
def unaffine(y,mi,b): return [sum(a*((v-z)%P) for a,v,z in zip(row,y,b))%P for row in mi]
def encrypt(x,m,b):
 n=len(x); k,r=divmod(n,3)
 if not n:return []
 if not k:raise ValueError('UNSUPPORTED_SHORT')
 out=[]
 for i in range(k-int(bool(r))):out.extend(affine(x[3*i:3*i+3],m,b))
 if r:
  c=affine(x[3*(k-1):3*k],m,b)
  d=affine(x[3*k:]+c[r:],m,b)
  out.extend(d+c[:r])
 return out

def decrypt(y,m,b):
 n=len(y); k,r=divmod(n,3)
 if not n:return []
 if not k:raise ValueError('UNSUPPORTED_SHORT')
 mi=inverse(m)
 if mi is None:raise ValueError('SINGULAR_MATRIX')
 out=[]
 for i in range(k-int(bool(r))):out.extend(unaffine(y[3*i:3*i+3],mi,b))
 if r:
  v=unaffine(y[3*(k-1):3*k],mi,b)
  c=y[3*k:]+v[r:]
  out.extend(unaffine(c,mi,b)+v[:r])
 return out

def oracle_encrypt(x,m,b):
 """Expanded scalar map and separately assembled tail, not encrypt() calls."""
 def f(v):
  a,c,d=v
  return [(m[i][0]*a+m[i][1]*c+m[i][2]*d+b[i])%P for i in range(3)]
 if len(x)<3:
  if x:raise ValueError('UNSUPPORTED_SHORT')
  return []
 blocks=[list(x[i:i+3]) for i in range(0,len(x),3)]
 if len(blocks[-1])==3:return sum([f(v) for v in blocks],[])
 z=blocks.pop(); last=blocks.pop(); c=f(last)
 stolen=f(list(z)+[c[i] for i in range(len(z),3)])
 return sum([f(v) for v in blocks],[])+stolen+[c[i] for i in range(len(z))]

def identify(x,y):
 rows=[v+[1] for v in x]
 reduced=rref(rows,y)
 result={'status':None,'complete_triples':len(x),'rank':reduced['rank'],
  'system_rows':rows,'system_targets':y,'rank_reduction':reduced,
  'basis_complete_triple_indices':None,'M':None,'b':None,'M_inverse':None}
 if reduced['inconsistent']:
  result['status']='CONTRADICTION_AUGMENTED';return result
 if reduced['rank']<4:
  result['status']='UNIDENTIFIED';return result
 basis=next(v for v in itertools.combinations(range(len(rows)),4) if rank([rows[i] for i in v])==4)
 coefficients=mmul(inverse([rows[i] for i in basis]),[y[i] for i in basis])
 m=[[coefficients[j][i] for j in range(3)] for i in range(3)]; b=coefficients[3]
 result.update(basis_complete_triple_indices=list(basis),M=m,b=b,M_inverse=inverse(m),determinant=det3(m))
 result['status']='SINGULAR_MATRIX' if result['M_inverse'] is None else 'IDENTIFIED'
 return result

def check_prefix(codes,seqs,shared_capacity):
 k,r=divmod(len(codes),3)
 x=[codes[i*3:i*3+3] for i in range(k)]
 first=next(iter(seqs.values()))
 y=[first[i*3:i*3+3] for i in range(k)]
 result=identify(x,y)
 all_full=k*3*len(seqs); all_partial=r*len(seqs)
 result['available_constraints']={'complete_triples_per_message':k,'complete_scalar_coordinates_all_messages':all_full,
  'partial_scalar_coordinates_all_messages':all_partial,'total_known_scalar_coordinates_all_messages':all_full+all_partial,
  'distinct_identification_rows':k,'shared_complete_rows_not_independent':True}
 result['checking']={'rank_rows_checked':k,'rank_target_coordinates_checked':k*3,
  'post_identification_complete_triples_checked':0,'post_identification_partial_coordinates_checked':0}
 result['partial_cipher_triples']=[{'message':name,'canonical_raw_indices':list(range(3*k+1,3*k+4)),
  'ciphertext':ys[3*k:3*k+3], 'known_plaintext_indices':codes[3*k:],
  'raw_indices_beyond_shared_range':[i for i in range(3*k+1,3*k+4) if i>shared_capacity]}
  for name,ys in seqs.items()] if r else []
 if result['status']!='IDENTIFIED':return result
 m,b,mi=result['M'],result['b'],result['M_inverse']
 for name,ys in seqs.items():
  for i,plain in enumerate(x):
   want=affine(plain,m,b); actual=ys[3*i:3*i+3]
   result['checking']['post_identification_complete_triples_checked']+=1
   if want!=actual:
    result['status']='CONTRADICTION_COMPLETE';result['contradiction']={'message':name,'triple':i,'expected':want,'actual':actual};return result
  if r:
   actual_plain=unaffine(ys[3*k:3*k+3],mi,b)
   for j in range(r):
    result['checking']['post_identification_partial_coordinates_checked']+=1
    if actual_plain[j]!=codes[3*k+j]:
     result['status']='CONTRADICTION_PARTIAL';result['contradiction']={'message':name,'known_plaintext_coordinate':3*k+j,
      'consumed_cipher_raw_indices':list(range(3*k+1,3*k+4)),'expected':codes[3*k+j],'actual':actual_plain[j]};return result
 result['status']='COMPLETE_CRIB_HIT';return result

def controls(alphabets):
 rng=random.Random(SEED); counters=collections.Counter(); cases=[]
 texts=['HELLO TRAVELLER! THIS IS A KNOWN CONTROL.',
        'HYV\u00c4\u00c4 P\u00c4IV\u00c4\u00c4! T\u00c4M\u00c4 ON TUNNETTU VIESTI.',
        'A MESSAGE FOR YOU. THE KEY IS SUPPLIED.',
        'TERVETULOA MATKAAJA. KAIKKI MERKIT S\u00c4ILYV\u00c4T.']
 needed=set(''.join(texts))
 alphabet=next(a for a in alphabets if needed<=set(a['characters']))
 chars=alphabet['characters']; seen=set()
 for ci in range(4):
  while True:
   m=[[rng.randrange(P) for _ in range(3)] for _ in range(3)]; b=[rng.randrange(P) for _ in range(3)]
   stamp=tuple(sum(m,[])+b)
   if det3(m) and stamp not in seen:break
  seen.add(stamp)
  assert inverse(m)==cofactor_inverse(m)
  prefix=[0,0,0,1,0,0,0,1,0,0,0,1]+[rng.randrange(P) for _ in range(12)]
  length=(19,20,21,22)[ci]
  plain={name:prefix+[chars.index(c) for c in texts[(ci+j)%4]]+[j,ci,7]
         for j,name in enumerate(('freshA','freshB','freshC'))}
  ciphers={name:encrypt(v,m,b) for name,v in plain.items()}
  trial=check_prefix(prefix[:length],ciphers,24)
  assert trial['status']=='COMPLETE_CRIB_HIT' and trial['M']==m and trial['b']==b
  assert trial['basis_complete_triple_indices']==[0,1,2,3]
  for name,x in plain.items():
   y=ciphers[name]
   assert y==oracle_encrypt(x,m,b)
   assert decrypt(y,m,b)==x
   text=''.join(chars[v] for v in decrypt(y,m,b))
   parsed=[chars.index(c) for c in text]
   assert encrypt(parsed,m,b)==y
   assert encrypt(parsed[15:],m,b)==y[15:]
   assert decrypt(y[15:],m,b)==x[15:]
   assert decrypt(list(y),m,b)==x
   counters['fresh_full_plaintext_recoveries']+=1; counters['fresh_carried_body_roundtrips']+=1
  cases.append({'id':'FRESH'+str(ci+1),'M':m,'b':b,'determinant':det3(m),'known_crib_length':length,
   'alphabet_id':alphabet['id'],'basis':trial['basis_complete_triple_indices'],
   'plaintexts':{k:''.join(chars[v] for v in x) for k,x in plain.items()},
   'ciphertexts':ciphers,'complete_key_exact':True,'complete_plaintext_exact':True})
  for n in range(65):
   x=[rng.randrange(P) for _ in range(n)]
   if n in (1,2):
    for f in (encrypt,oracle_encrypt):
     try:f(x,m,b)
     except ValueError as e:assert str(e)=='UNSUPPORTED_SHORT'
     else:raise AssertionError('short encoder unexpectedly accepted')
    try:decrypt(x,m,b)
    except ValueError as e:assert str(e)=='UNSUPPORTED_SHORT'
    else:raise AssertionError('short decoder unexpectedly accepted')
    counters['unsupported_short_fixtures']+=1;continue
   y=encrypt(x,m,b)
   assert y==oracle_encrypt(x,m,b) and decrypt(y,m,b)==x and len(y)==n
   counters['all_tail_length_roundtrips']+=1
   if n>=3:
    bad=list(y);bad[-1]=(bad[-1]+1)%P
    assert decrypt(bad,m,b)!=x and encrypt(x,m,b)!=bad
    assert encrypt(decrypt(bad,m,b),m,b)==bad
    counters['deliberate_tail_corruption_changed_known_plaintext']+=1
  # Complete triple corruption and a known partial coordinate corruption.
  seqs={k:list(v) for k,v in ciphers.items()}
  seqs['freshA'][0]=(seqs['freshA'][0]+1)%P
  assert check_prefix(prefix[:length],seqs,24)['status'].startswith('CONTRADICTION')
  counters['complete_corruption_rejected']+=1
  if length%3:
   seqs={k:list(v) for k,v in ciphers.items()}; pos=3*(length//3)
   px=list(plain['freshC'][pos:pos+3]);px[0]=(px[0]+1)%P
   seqs['freshC'][pos:pos+3]=affine(px,m,b)
   assert check_prefix(prefix[:length],seqs,20)['status']=='CONTRADICTION_PARTIAL'
   counters['per_message_partial_corruption_rejected']+=1
 # Independent modular inverse and full matrix checks.
 for a in range(1,P):
  assert pow(a,-1,P)==pow(a,P-2,P) and a*pow(a,-1,P)%P==1
  counters['scalar_inverses']+=1
 for _ in range(100):
  m=[[rng.randrange(P) for _ in range(3)] for _ in range(3)]
  assert inverse(m)==cofactor_inverse(m)
  if det3(m):assert mmul(m,inverse(m))==[[int(i==j) for j in range(3)] for i in range(3)]
  counters['independent_matrix_inverse_fixtures']+=1
 m=[[1,2,3],[0,1,4],[0,0,1]];b=[7,8,9]
 xs=[[0,0,0],[0,0,0],[1,0,0],[0,1,0],[0,0,1],[2,3,4]]
 ys=[affine(x,m,b) for x in xs];t=identify(xs,ys)
 assert t['status']=='IDENTIFIED' and t['basis_complete_triple_indices']==[0,2,3,4]
 assert t['M']==m and t['b']==b
 counters['lexicographic_basis_fixture']+=1
 same=[[1,2,3]]*4;sy=[affine(x,m,b) for x in same]
 assert identify(same,sy)['status']=='UNIDENTIFIED'
 sy[-1]=[(v+int(i==0))%P for i,v in enumerate(sy[-1])]
 t=identify(same,sy);assert t['status']=='CONTRADICTION_AUGMENTED' and t['rank']==1
 witness=t['rank_reduction']['witness'];combo=witness['original_row_combination']
 assert all(sum(combo[i]*(same[i]+[1])[j] for i in range(4))%P==0 for j in range(4))
 assert any(sum(combo[i]*sy[i][j] for i in range(4))%P for j in range(3))
 counters['rank_deficient_consistent_fixture']+=1;counters['rank_deficient_inconsistent_fixture']+=1
 singular=[[1,2,3],[2,4,6],[3,6,9]]
 assert identify(xs,[affine(x,singular,b) for x in xs])['status']=='SINGULAR_MATRIX'
 counters['singular_fullrank_fixture']+=1
 # A partial known pair must use its whole observed triple, including c21.
 ident=[[int(i==j) for j in range(3)] for i in range(3)]
 codes=[0,0,0,1,0,0,0,1,0,0,0,1]+list(range(12,20))
 seqs={'one':codes+[5,8,9,10,11,12], 'two':codes+[6,9,8,7,6,5]}
 t=check_prefix(codes,seqs,20)
 assert t['status']=='COMPLETE_CRIB_HIT'
 assert all(v['raw_indices_beyond_shared_range']==[21] for v in t['partial_cipher_triples'])
 counters['partial_cipher_suffix_not_shared_fixture']+=1
 assert encrypt([5,5,5],ident,[0,0,0])==[5,5,5]
 counters['adjacent_repeat_allowed_scope_witness']+=1
 # Header aligned at15; metadata changes do not change the cipher event list.
 for c0 in (0,1,82):
  wire=[c0]+list(cases[0]['ciphertexts']['freshA'])
  assert decrypt(wire[1:],cases[0]['M'],cases[0]['b'])==[chars.index(c) for c in cases[0]['plaintexts']['freshA']]
 counters['metadata_independence_fixtures']=3
 return {'schema':SCHEMA,'status':'PASS','seed':SEED,'four_distinct_fully_identified_keys':len(seen),
  'counters':dict(counters),'fresh_controls':cases,
  'scope':'Known supplied synthetic plaintext/key fixtures; no hidden-answer or solver recovery claim. CTS is bijective, not authenticated; corruption changes the supplied expected plaintext.'}

def load_sources(root):
 pins=[]
 for rel in META:
  item=pin(root/rel,rel)
  if rel in EXPECTED:assert item['sha256']==EXPECTED[rel],rel
  pins.append(item)
 registry=json_read(root/REGISTRY); alphas=registry['alphabets']
 assert len(alphas)==29 and [a['id'] for a in alphas]==['P83-%03d'%i for i in range(1,30)]
 for a in alphas:
  assert len(a['characters'])==len(set(a['characters']))==83
  assert raw_sha(a['characters'].encode('utf-8'))==a['UTF8_sha256']
 packet=json_read(root/PREFIXES); cribs=[]
 assert len(packet['cribs'])==38
 for s in packet['cribs']:
  assert len(s['text'])==s['length_codepoints'] and raw_sha(s['text'].encode('utf-8'))==s['UTF8_sha256']
  cribs.append({'id':s['id'],'text':s['text'],'kind':'SOC','length':len(s['text']),
   'UTF8_sha256':s['UTF8_sha256'],'source_instance_ids':s['source_instance_ids'],
   'provenance':'unchanged sourced prefix packet; current English localization, unauthenticated October wording'})
 plan=(root/'notes/CRIB_ATTACK_PLAN.md').read_text(encoding='utf-8-sig')
 for line_no,line in enumerate(plan.splitlines(),1):
  match=re.match(r'^\| (G\d{2}) \| ([^|]+) \| ([^|]+) \| (\d+) \| GENERATED GUESS \|$',line)
  if not match:continue
  cid,kind,text,length=match.groups()
  assert len(text)==int(length)
  norm=' '.join(unicodedata.normalize('NFC',unicodedata.normalize('NFC',text).upper()).split())
  assert norm==text
  cribs.append({'id':cid,'text':text,'kind':'GEN','length':len(text),'UTF8_sha256':raw_sha(text.encode('utf-8')),
   'source_note':'notes/CRIB_ATTACK_PLAN.md','source_line':line_no,'language_type':kind,'provenance':'GENERATED GUESS; not a sourced Noita quote or supplied historical plaintext'})
 assert len(cribs)==46 and [v['id'] for v in cribs[38:]]==['G%02d'%i for i in range(1,9)]
 return alphas,cribs,pins

def fresh_out(path):
 path=Path(path)
 if path.exists() and any(path.iterdir()):raise ValueError('Refusing nonempty output directory; use a fresh --out path')
 path.mkdir(parents=True,exist_ok=True);(path/'generated').mkdir(exist_ok=True)
 return path

def prepare(root,out):
 alphas,cribs,pins=load_sources(root)
 control=controls(alphas) # Must precede any ciphertext input read.
 out=fresh_out(out)
 source=Path(__file__).read_bytes();(out/'generated/EXECUTED_SOURCE.py').write_bytes(source)
 source_pin=pin(Path(__file__),'scripts/tier1_crib_affine_trigraph.py')
 source_pin['canonical_LF_sha256']=raw_sha(source.replace(b'\r\n',b'\n'))
 save(out/'CONTROLS.json',control)
 save(out/'generated/SOURCE_MENU.json',{'alphabets':alphas,'cribs':cribs,'rule':RULE})
 capacity=collections.Counter()
 for a in alphas:
  for c in cribs:
   for gid,names,limit in GROUPS:
    unsupported=bool(set(c['text'])-set(a['characters']));overlong=c['length']>limit
    capacity['nominal']+=1
    capacity['unsupported']+=int(unsupported);capacity['overlength']+=int(overlong)
    capacity['union_ineligible']+=int(unsupported or overlong)
    capacity['eligible']+=int(not(unsupported or overlong))
 inputs={'schema':SCHEMA,'status':'PREPARED_CONTROLS_PASS_BEFORE_EYE_ACCESS',
  'date':datetime.datetime.now(datetime.timezone.utc).isoformat(),'rule':RULE,'seed':SEED,
  'source':source_pin,'executed_snapshot':pin(out/'generated/EXECUTED_SOURCE.py','generated/EXECUTED_SOURCE.py'),
  'input_allowlist_metadata':pins,'conditional_eye_input':{'path':EYE,'sha256':EXPECTED[EYE],'access_rule':'run stage only after own controls and source snapshot pin pass'},
  'control_pin':pin(out/'CONTROLS.json','CONTROLS.json'),'prepared_capacity_counts':dict(capacity),
  'all_nine_prior_information':'public support0..82, lengths and shared group starts already known; no blind or fresh held-out claim',
  'duplicates':'Prior affine2x2 digraph and keyword82 shear-pair use different blocksize/rule; no prior source imported/executed, no broad family novelty claim.',
  'dependencies':'Python standard library only; local cached exact metadata packets; no external code, corpus or source payload',
  'owned_paths':['scripts/tier1_crib_affine_trigraph.py','results/tier1_crib_affine_trigraph_20261011/**']}
 save(out/'INPUTS.json',inputs)
 print(json.dumps({'stage':'prepare','source':source_pin,'controls':control['counters'],'four_keys':control['four_distinct_fully_identified_keys'],'capacity':dict(capacity)},ensure_ascii=False))

def verified_prepared(out):
 inputs=json_read(out/'INPUTS.json')
 assert inputs['status']=='PREPARED_CONTROLS_PASS_BEFORE_EYE_ACCESS'
 assert pin(Path(__file__))['sha256']==inputs['source']['sha256']
 assert pin(out/'generated/EXECUTED_SOURCE.py')['sha256']==inputs['source']['sha256']
 assert pin(out/'CONTROLS.json')['sha256']==inputs['control_pin']['sha256']
 assert json_read(out/'CONTROLS.json')['status']=='PASS'
 return inputs

def load_eye(root,out):
 item=pin(root/EYE,EYE);assert item['sha256']==EXPECTED[EYE]
 data=json_read(root/EYE)
 assert isinstance(data,dict) and isinstance(data.get('messages'),dict)
 assert list(data['messages'])==list(ORDER)
 messages={}
 for name,n in zip(ORDER,LENGTHS):
  record=data['messages'][name];assert isinstance(record,dict) and isinstance(record.get('values'),list)
  v=record['values'];assert len(v)==n and all(type(x) is int and 0<=x<P for x in v)
  messages[name]=list(v)
 assert set(sum(messages.values(),[]))==set(range(P))
 for gid,names,limit in GROUPS:
  assert all(messages[name][1:limit+1]==messages[names[0]][1:limit+1] for name in names)
 save(out/'generated/INPUT_ACCESS.json',{'date':datetime.datetime.now(datetime.timezone.utc).isoformat(),
  'eye_input_pin':item,'source_sha256_before_candidate_decode':pin(Path(__file__))['sha256'],
  'control_status':'PASS','ordered_names':list(ORDER),'literal_lengths':list(LENGTHS),
  'values_identity_support':list(range(83)),'metadata_c0_not_plaintext':True})
 return messages,item

def source_record(a,c,gid,names,limit):
 unsupported=sorted(set(c['text'])-set(a['characters']))
 overlong=c['length']>limit
 return {'attempt_id':a['id']+'-'+c['id']+'-'+gid,'alphabet_id':a['id'],'alphabet_order_sha256':a['UTF8_sha256'],
  'crib_id':c['id'],'crib':c['text'],'crib_UTF8_sha256':c['UTF8_sha256'],'crib_kind':c['kind'],
  'crib_provenance':{k:v for k,v in c.items() if k not in ('text','id')},
  'group':gid,'message_names':list(names),'shared_range_canonical_raw':[1,limit],
  'whole_crib_length':c['length'],'unsupported_symbols':unsupported,
  'unsupported_codepoints':['U+%04X'%ord(x) for x in unsupported],'overlength':overlong,
  'rule_reference':'INPUTS.json.rule; generated/SOURCE_MENU.json complete alphabet/crib membership and order',
  'complete_key':None,'status':'CAPACITY_INELIGIBLE' if unsupported or overlong else 'ELIGIBLE'}

def decode_candidate(key,alphabet,messages,cid):
 chars=alphabet['characters'];m,b=key['M'],key['b'];outputs=[]
 for alias,name in zip(ALIASES,ORDER):
  wire=messages[name];events=wire[1:];x=decrypt(events,m,b)
  assert len(x)==len(events) and all(0<=v<P for v in x)
  text=''.join(chars[v] for v in x)
  from_text=[chars.index(c) for c in text]
  full=encrypt(from_text,m,b)==events
  body=encrypt([chars.index(c) for c in text[15:]],m,b)==events[15:]
  wire_replay=encrypt(x,m,b)==events
  assert full and body and wire_replay
  assert decrypt(events[15:],m,b)==x[15:]
  outputs.append({'message':name,'alias':alias,'metadata_c0':wire[0],'event_length':len(events),
   'full_plaintext':text,'header15':text[:15],'body':text[15:],
   'plaintext_indices':x,'ciphertext_events':events,'tail_residue':len(events)%3,
   'ordinary_from_text_full_reencryption':full,'ordinary_from_text_body_reencryption':body,
   'numerical_wire_replay':wire_replay,'invalid_unknown_slots':0,'reading_status':'COMPUTED_UNREAD'})
 return {'candidate_id':cid,'complete_key':key,'alphabet_id':alphabet['id'],'alphabet_characters':chars,
  'framing':RULE['framing'],'outputs':outputs,'reading_status':'COMPUTED_UNREAD'}

def run(root,out):
 inputs=verified_prepared(out)
 if (out/'generated/ATTEMPTS.json.gz').exists():raise ValueError('Actual run already exists; no rerun into historical output')
 menu=json_read(out/'generated/SOURCE_MENU.json');alphas=menu['alphabets'];cribs=menu['cribs']
 messages,eye_pin=load_eye(root,out)
 attempts=[];counts=collections.Counter();rank_counts=collections.Counter();status_by_kind=collections.defaultdict(collections.Counter)
 complete_keys={};key_refs=collections.defaultdict(list);by_alphabet={a['id']:a for a in alphas}
 for a in alphas:
  for crib in cribs:
   for gid,names,limit in GROUPS:
    row=source_record(a,crib,gid,names,limit)
    counts['nominal_attempts']+=1;counts['unsupported_attempts']+=int(bool(row['unsupported_symbols']));counts['overlength_attempts']+=int(row['overlength'])
    if row['status']=='CAPACITY_INELIGIBLE':
     counts['capacity_ineligible_union']+=1;status_by_kind[crib['kind']][row['status']]+=1;attempts.append(row);continue
    counts['eligible_attempts']+=1
    codes=[a['characters'].index(c) for c in crib['text']]
    # Opening constraints must remain wholly in the ordinary-block region.
    consumed=3*((len(codes)+2)//3)
    for name in names:
     n=len(messages[name])-1;k,r=divmod(n,3)
     ordinary_count=3*(k-int(bool(r)))
     assert consumed<=ordinary_count,(name,consumed,ordinary_count)
    seqs={name:messages[name][1:] for name in names}
    trial=check_prefix(codes,seqs,limit);row.update(trial)
    row['known_plaintext_indices']=codes
    row['consumed_crib_cipher_raw_indices']=list(range(1,consumed+1))
    row['normal_opening_no_actual_tail_overlap']=True
    rank_counts[str(trial['rank'])]+=1;counts[trial['status']]+=1;status_by_kind[crib['kind']][trial['status']]+=1
    counts['rank_rows_checked']+=trial['checking']['rank_rows_checked'];counts['rank_target_coordinates_checked']+=trial['checking']['rank_target_coordinates_checked']
    counts['post_identification_complete_triples_checked']+=trial['checking']['post_identification_complete_triples_checked']
    counts['post_identification_partial_coordinates_checked']+=trial['checking']['post_identification_partial_coordinates_checked']
    counts['available_known_scalar_coordinates_all_messages']+=trial['available_constraints']['total_known_scalar_coordinates_all_messages']
    counts['available_distinct_identification_rows']+=trial['available_constraints']['distinct_identification_rows']
    counts['partial_triple_message_records']+=len(trial['partial_cipher_triples'])
    counts['partial_cipher_coordinates_beyond_shared_range']+=sum(len(v['raw_indices_beyond_shared_range']) for v in trial['partial_cipher_triples'])
    if trial['M'] is not None:
     row['complete_key']={'M':trial['M'],'b':trial['b'],'basis_complete_triple_indices':trial['basis_complete_triple_indices'],
      'M_inverse':trial['M_inverse'],'determinant':trial['determinant']}
     counts['fully_derived_matrix_offsets']+=1
    if trial['status']=='COMPLETE_CRIB_HIT':
     stamp=(a['characters'],tuple(sum(trial['M'],[])),tuple(trial['b']))
     if stamp not in complete_keys:
      cid='TRIKEY%04d'%(len(complete_keys)+1)
      complete_keys[stamp]={'candidate_id':cid,'alphabet_id':a['id'],'M':trial['M'],'b':trial['b']}
     row['candidate_id']=complete_keys[stamp]['candidate_id'];key_refs[row['candidate_id']].append(row['attempt_id'])
    attempts.append(row)
 candidates=[]
 for key in complete_keys.values():
  candidate=decode_candidate(key,by_alphabet[key['alphabet_id']],messages,key['candidate_id'])
  candidate['supporting_attempt_ids']=key_refs[key['candidate_id']];candidates.append(candidate)
 counts['deduplicated_complete_candidates']=len(candidates)
 counts['all_nine_candidate_transcripts']=9*len(candidates)
 counts['candidate_plaintext_characters']=sum(sum(len(v['full_plaintext']) for v in c['outputs']) for c in candidates)
 counts['ordinary_full_reencryption_checks']=9*len(candidates);counts['ordinary_body_reencryption_checks']=9*len(candidates)
 counts['numerical_wire_checks']=9*len(candidates)
 gzsave(out/'generated/ATTEMPTS.json.gz',{'schema':SCHEMA,'rule':RULE,'attempts':attempts})
 save(out/'generated/CANDIDATES.json',{'schema':SCHEMA,'status':'COMPUTED_UNREAD' if candidates else 'NO_COMPLETE_CANDIDATES','candidates':candidates})
 save(out/'generated/RUN_COUNTS.json',{'counts':dict(counts),'rank_counts':dict(rank_counts),
  'status_by_crib_kind':{k:dict(v) for k,v in status_by_kind.items()},'eye_input':eye_pin,
  'group_definitions':GROUPS,'messages':list(ORDER),'source_sha256':inputs['source']['sha256']})
 save(out/'generated/INSPECTION.json',{'status':'COMPUTED_UNREAD' if candidates else 'NO_CANDIDATE_READING_APPLICABLE',
  'read_candidate_ids':[],'read_output_count':0,'claims':'No unread candidate credited as NOTHING; marker stage only after actual full/header/body inspection.'})
 lines=['# Affine trigraph83 fixed crib tuple rows','',
  'All29 fixed ordered alphabets,38 unchanged sourced prefixes and8 generated guesses. No historical supplied-word credit.',
  'Full equations, raw ciphertext constraints, ranks, contradiction witnesses, basis and actual matrix/offset (if identified) are retained in generated/ATTEMPTS.json.gz.',
  '', '| Tuple | Crib kind | Group | Status | Rank | Derived key | Partial consumed beyond shared |',
  '| --- | --- | --- | --- | ---: | --- | --- |']
 for row in attempts:
  key=row.get('candidate_id','derived rejected' if row.get('complete_key') else 'unidentified / none')
  beyond=sorted(set(sum([v['raw_indices_beyond_shared_range'] for v in row.get('partial_cipher_triples',[])],[])))
  lines.append('| '+row['attempt_id']+' | '+row['crib_kind']+' | '+row['group']+' | '+row['status']+' | '+str(row.get('rank',''))+' | '+key+' | '+str(beyond)+' |')
 (out/'KEY_TRIAL_ROWS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')
 assert pin(Path(__file__))['sha256']==inputs['source']['sha256']
 print(json.dumps({'stage':'run','counts':dict(counts),'rank_counts':dict(rank_counts),'candidate_ids':[c['candidate_id'] for c in candidates]},ensure_ascii=False))

def read_candidates(out,start,stop):
 verified_prepared(out)
 candidates=json_read(out/'generated/CANDIDATES.json')['candidates']
 assert 0<=start<=stop<=len(candidates)
 for candidate in candidates[start:stop]:
  print('CANDIDATE',candidate['candidate_id'],json.dumps(candidate['complete_key']))
  for v in candidate['outputs']:
   print(v['message'],'FULL',json.dumps(v['full_plaintext'],ensure_ascii=False))
   print('HEADER15',json.dumps(v['header15'],ensure_ascii=False),'BODY',json.dumps(v['body'],ensure_ascii=False))

def mark(out,ids):
 verified_prepared(out)
 candidates=json_read(out/'generated/CANDIDATES.json')['candidates'];known={c['candidate_id'] for c in candidates}
 assert set(ids)<=known
 inspection=json_read(out/'generated/INSPECTION.json')
 inspection['read_candidate_ids']=sorted(set(inspection['read_candidate_ids'])|set(ids))
 inspection['read_output_count']=9*len(inspection['read_candidate_ids'])
 inspection['status']='ALL_CANDIDATES_READ' if set(inspection['read_candidate_ids'])==known else 'PARTIALLY_READ'
 inspection['claim']='Actual full/header15/body reading, all slots preserved; tiny chance fragments are not SIGNAL.'
 save(out/'generated/INSPECTION.json',inspection)

def finalize(out):
 inputs=verified_prepared(out);run_data=json_read(out/'generated/RUN_COUNTS.json');counts=run_data['counts']
 candidates=json_read(out/'generated/CANDIDATES.json')['candidates'];inspection=json_read(out/'generated/INSPECTION.json')
 read_ids=set(inspection['read_candidate_ids']);unread=[c['candidate_id'] for c in candidates if c['candidate_id'] not in read_ids]
 if unread or counts.get('UNIDENTIFIED',0):verdict='UNCLEAR'
 elif candidates:verdict='NOTHING_READ_CANDIDATES' # Marker requires manual inspection before this status.
 else:verdict='NOTHING'
 result={'schema':SCHEMA,'status':verdict,'rule':RULE,'counts':counts,'rank_counts':run_data['rank_counts'],
  'status_by_crib_kind':run_data['status_by_crib_kind'],'source':inputs['source'],'control_status':'PASS',
  'four_fresh_fully_identified_keys':4,'eye_input':run_data['eye_input'],'reading':inspection,
  'unread_candidate_ids':unread,'complete_candidate_ids':[c['candidate_id'] for c in candidates],
  'interpretation':'Only this affine3x3 plus offset, fixed alphabets/cribs, c0-metadata/c1-phase0 and exact final-tail adaptation is tested. Consistent deficient systems remain unidentified. Contradictions are exact known-plaintext compatibility failures, not language scoring or a family-wide exclusion.',
  'limits':['All nine known/exposed; shared openings are duplicate constraints, not independent evidence.',
   'Source current-English wording not authenticated October2020 text; generated guesses not sourced quotations.',
   'No universal no-adjacent-repeat, output-flatness, mod101, actual isomorph or Noita-authorship explanation.',
   'No offsets, guessed deficient completion, new words/alphabet/key menus, scorer/null/pvalue or historical word-pair credit.'],
  'source_unchanged_after_eye_access':True,'source_edits_after_candidate_run':0,
  'generated_manifest':[], 'regeneration':'SCOPE_REGEN.md'}
 generated=out/'generated'
 for path in sorted(generated.iterdir()):
  if path.is_file():result['generated_manifest'].append(pin(path,'generated/'+path.name))
 save(out/'RESULT.json',result)
 save(out/'READING.json',{'status':inspection['status'],'read_candidate_ids':inspection['read_candidate_ids'],
  'read_output_count':inspection['read_output_count'],'unread_candidate_ids':unread,
  'no_complete_candidate_text_if_zero':not candidates,'claims':'Computed and read coverage are separate. No unread plaintext classified NOTHING.'})
 commands=['python scripts/tier1_crib_affine_trigraph.py --root . --out results/FRESH_REGEN_AFFINE_TRIGRAPH --stage prepare',
  'python scripts/tier1_crib_affine_trigraph.py --root . --out results/FRESH_REGEN_AFFINE_TRIGRAPH --stage run',
  'python scripts/tier1_crib_affine_trigraph.py --root . --out results/FRESH_REGEN_AFFINE_TRIGRAPH --stage finalize']
 note='''# Scope and regeneration\n\nOne fixed affine trigraph83 adaptation; complete recipe, inputs and source pin in INPUTS.json. Python standard library only. Synthetic seed 2026101139; no statistical null. All ciphertext labels are canonical literal integers0..82.\n\nColumn vectors y=M*x+b modulo83. Four affine-independent complete crib triples derive M,b; augmented contradictions are checked first. Rank-deficient consistent systems are UNIDENTIFIED; no completion. Partial final crib coordinates consume an entire observed triple separately in each group message, including c21 beyond group B shared range20. This is an actual suffix constraint. Identification/check counts remain separate from all available known coordinates.\n\nc0 is metadata, c1 starts block phase0. Header15/bodyc16 is block aligned. Exact ciphertext stealing covers final residues1/2 after at least one complete triple; empty is empty and length1/2 unsupported. Full text excludes c0; body ordinary reencryption uses the same key and block-aligned suffix, retaining the final-tail convention. Numerical replay does not substitute for ordinary text reencryption or readability.\n\nFresh portable commands (never overwrite historical package):\n\n```\n'''+ '\n'.join(commands)+'''\n```\n\nIf complete candidates exist, run `--stage read --start 0 --stop N` in bounded batches and actually inspect all full/header15/body outputs. Only afterwards use `--stage mark --ids TRIKEY0001 ...` for those read. Then finalize. An unread candidate remains UNCLEAR. No candidate text exists when the complete-candidate count is zero.\n\nRESULT.json.generated_manifest contains package-relative raw byte SHA256/size pins. Gzip pins are raw archive bytes only, with deterministic mtime0. Restore exact root metadata from INPUTS pins, and preserve exact executed source in generated/EXECUTED_SOURCE.py. No old module imports, source retrieval, game execution, truth/private data, broad file search, solver, scoring or p-value. All nine were already exposed. This supplies0 historical word-pair credit, no authored Noita claim and no universal no-repeat/isomorph/mod101 explanation.\n'''
 (out/'SCOPE_REGEN.md').write_text(note,encoding='utf-8',newline='\n')
 assert pin(Path(__file__))['sha256']==inputs['source']['sha256']
 print(json.dumps({'stage':'finalize','status':verdict,'counts':counts,'reading':inspection,'unread':unread,'compact_pins':{f:pin(out/f,f) for f in ('INPUTS.json','RESULT.json','CONTROLS.json','KEY_TRIAL_ROWS.md','READING.json','SCOPE_REGEN.md')}},ensure_ascii=False))

def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('--root',type=Path,required=True);parser.add_argument('--out',type=Path,required=True)
 parser.add_argument('--stage',choices=('prepare','run','read','mark','finalize'),required=True)
 parser.add_argument('--start',type=int,default=0);parser.add_argument('--stop',type=int,default=0)
 parser.add_argument('--ids',nargs='*',default=[])
 args=parser.parse_args();root=args.root.resolve();out=args.out.resolve()
 if args.stage=='prepare':prepare(root,out)
 elif args.stage=='run':run(root,out)
 elif args.stage=='read':read_candidates(out,args.start,args.stop)
 elif args.stage=='mark':mark(out,args.ids)
 else:finalize(out)
if __name__=='__main__':main()
