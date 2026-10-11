#!/usr/bin/env python3
"""Fixed F83 affine ciphertext-feedback digraph known-plaintext screen.
Own implementation only; no previous project modules imported/executed.
"""
import argparse
import gzip
import hashlib
import itertools
import json
import pathlib
import re
from collections import Counter
from datetime import datetime, timezone

MOD = 83
FRAME = 'c0_metadata_c1_pair_phase0_virtual_previous_pair_zero_header15_body_c16_carry'
META = [
 'AGENTS.md', 'notes/SOLVE_GOAL.md', 'notes/IDEAS.md', 'data/research-map.json',
 'notes/CRIB_ATTACK_PLAN.md', 'notes/PLAINTEXT_ALPHABETS.md',
 'results/plaintext_alphabets_20261011/ALPHABETS.json',
 'results/tier1_base83_alphabet_bodies_20261011/ALPHABETS.json',
 'results/sourced_opening_cribs_20261011/COMPACT_PREFIXES.json',
 'results/kalevala_opening_cribs_20261011/COMPACT_PREFIXES.json',
 'scripts/tier1_sourced_crib_affine_digraph.py',
 'results/tier1_sourced_crib_affine_digraph_20261011/INPUTS.json',
 'results/tier1_sourced_crib_affine_digraph_20261011/RESULT.json']
PINS = {
 META[6]: '1d3e180b00852c056a314abb6431c407e4e3c6ff82cda9723c124fa0538e80f0',
 META[8]: 'ae204ee096a17b2f1dd6d189760c31eae837aacc689a95c27aa9c2d198692298',
 META[9]: '2f71b698ca92f38da6f5b78d8241a3a7b5331dce160fd9ee6fd23a994a70ab34'}
EYE = 'data/derived/messages.json'
EYE_SHA = 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
NAMES = ['east1','west1','east2','west2','east3','west3','east4','west4','east5']
LENGTHS = [99,103,118,102,137,124,119,120,114]
GROUPS = [('G24', ['east1','west1','east2'],24),
          ('G20', ['east4','west4','east5'],20)]
GEN = [
 ('G01','TERVETULOA MATKAAJA'),('G02','HYVÄÄ PÄIVÄÄ, ETSIJÄ'),
 ('G03','NOIDAN SALAINEN VIESTI'),('G04','KOLMISILMÄN SALAISUUS'),
 ('G05','WELCOME TO THE WORLD'),('G06','GREETINGS, TRAVELLER'),
 ('G07','A MESSAGE FOR YOU'),('G08','THE SONG OF KALEVALA')]
RULE = {
 'equation':'y[j]=M*p[j]+N*y[j-1]+b over F83, column-vector pairs; 10 residues',
 'key_conditions':'det(M)!=0 and det(T)!=0; T=[M[:,0],M[:,1]+N[:,1]]',
 'regressors':'[p[2j],p[2j+1],actual_previous_cipher_pair0,actual_previous_cipher_pair1,1]',
 'identification':'augmented inconsistency first; consistent rank<5 UNIDENTIFIED; earliest lexicographic five independent complete rows; no guessed completion',
 'verification':'every available full equation across all three members; then inverse actual complete pair for each odd final known prefix coordinate',
 'reset':'same key and previous ciphertext pair(0,0) per original message',
 'framing':FRAME,
 'header':'15 plaintext symbols p0..p14 from c1..c15; body p15 starts at c16, the second coordinate of a pair',
 'odd_tail':'U=M*X+N*prev+b; V=M*(z,U1)+N*U+b; emit(V0,V1,U0)',
 'odd_inverse':'solve T*(z,U1)=V-N[:,0]*U0-b; recover X=M^-1*(U-N*prev-b)',
 'lengths':'empty empty; singleton unsupported; even>=2 ordinary; odd>=3 fixed terminal triple',
 'partial':'known half uses actual complete ordinary ciphertext pair, no plaintext filler; prefix-tail overlap remains UNKNOWN',
 'body_reencryption':'retain p14, seed with actual pair c13,c14; encrypt p14 onward, check c15 then c16 onward; whole terminal triple retained',
 'source_menu':'30 fixed alphabet orders;38SOC+8GEN in each group;288KOC group-specific; unchanged text, no repair or trimming',
 'prior_overlap':'N=0 is exact old SOC affine-digraph subfamily; old negative scope does not preclude unrestricted N or GEN/KOC',
 'success':'substantive coherent uncribbed FI/EN with ordinary full and carried-body text reencryption; fits/printability are not SIGNAL',
 'limits':'all9 previously exposed; no universal no-repeat/isomorph/flatness/mod101, developer attribution, null, p-value or fitted solver; zero historical word-pair credit'}


def sha(b):
 return hashlib.sha256(b).hexdigest()


def pin(path, relative=None):
 b=path.read_bytes()
 d={'path':relative or str(path),'bytes':len(b),'sha256':sha(b)}
 if path.suffix not in ('.gz',):
  d['canonical_LF_sha256']=sha(b.replace(b'\r\n',b'\n'))
 return d


def dump(path, value):
 path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')


def load(path):
 return json.loads(path.read_text(encoding='utf-8-sig'))


def inv2(m):
 d=(m[0][0]*m[1][1]-m[0][1]*m[1][0])%MOD
 if not d:
  raise ValueError('singular matrix')
 k=pow(d,-1,MOD)
 return [[m[1][1]*k%MOD,-m[0][1]*k%MOD],[-m[1][0]*k%MOD,m[0][0]*k%MOD]]


def mv(m,v):
 return [(m[i][0]*v[0]+m[i][1]*v[1])%MOD for i in range(2)]


def tail_matrix(key):
 m,n,b=key
 return [[m[0][0],(m[0][1]+n[0][1])%MOD],
         [m[1][0],(m[1][1]+n[1][1])%MOD]]


def forward(x,prev,key):
 m,n,b=key
 a,d=mv(m,x),mv(n,prev)
 return [(a[i]+d[i]+b[i])%MOD for i in range(2)]


def reverse(y,prev,key):
 m,n,b=key
 z=mv(n,prev)
 return mv(inv2(m),[(y[i]-z[i]-b[i])%MOD for i in range(2)])


def encrypt(p,key,prev=(0,0)):
 inv2(key[0]); inv2(tail_matrix(key))
 n=len(p)
 if n==1:
  raise ValueError('unsupported singleton')
 end=n if n%2==0 else n-3
 out=[]; previous=list(prev)
 for i in range(0,end,2):
  previous=forward(p[i:i+2],previous,key); out.extend(previous)
 if n%2:
  u=forward(p[-3:-1],previous,key)
  v=forward([p[-1],u[1]],u,key)
  out.extend(v+[u[0]])
 return out


def decrypt(y,key,prev=(0,0)):
 inv2(key[0]); ti=inv2(tail_matrix(key))
 n=len(y)
 if n==1:
  raise ValueError('unsupported singleton')
 end=n if n%2==0 else n-3
 out=[]; previous=list(prev)
 for i in range(0,end,2):
  out.extend(reverse(y[i:i+2],previous,key)); previous=y[i:i+2]
 if n%2:
  v,u0=y[-3:-1],y[-1]; m,nn,b=key
  z,u1=mv(ti,[(v[i]-nn[i][0]*u0-b[i])%MOD for i in range(2)])
  out.extend(reverse([u0,u1],previous,key)+[z])
 return out


def rref(rows):
 a=[[v%MOD for v in row] for row in rows]; piv=[]; k=0
 for j in range(5):
  q=next((i for i in range(k,len(a)) if a[i][j]),None)
  if q is None: continue
  a[k],a[q]=a[q],a[k]
  f=pow(a[k][j],-1,MOD); a[k]=[(v*f)%MOD for v in a[k]]
  for i in range(len(a)):
   if i!=k and a[i][j]:
    t=a[i][j]; a[i]=[(x-t*z)%MOD for x,z in zip(a[i],a[k])]
  piv.append(j); k+=1
  if k==len(a): break
 return a,piv


def fit(equations):
 rows=[e['features']+e['y'] for e in equations]
 rr,piv=rref(rows)
 bad=next((r for r in rr if not any(r[:5]) and any(r[5:])),None)
 d={'rank':len(piv),'augmented_inconsistent':bad is not None,
    'complete_equations_available':len(rows),'complete_equations_evaluated':len(rows)}
 if bad is not None:
  d.update(status='AUGMENTED_CONTRADICTION',rref_contradiction=bad); return d
 if len(piv)<5:
  d['status']='UNIDENTIFIED'; return d
 coef=[r[5:] for r in rr[:5]]
 key=[[[coef[0][i],coef[1][i]] for i in range(2)],
      [[coef[2][i],coef[3][i]] for i in range(2)],coef[4]]
 basis=[]; br=[]; rank=0
 for i,row in enumerate(rows):
  _,p=rref(br+[row[:5]])
  if len(p)>rank:
   basis.append(i); br.append(row[:5]); rank=len(p)
   if rank==5: break
 d.update(key=key,basis_equation_indices=basis,status='IDENTIFIED')
 try: inv2(key[0])
 except ValueError: d['status']='SINGULAR_M'; return d
 try: inv2(tail_matrix(key))
 except ValueError: d['status']='SINGULAR_T'; return d
 d['T']=tail_matrix(key)
 return d


def equations_for(p,ys):
 eq=[]
 for name,y in ys.items():
  for j in range(len(p)//2):
   previous=y[2*j-2:2*j] if j else [0,0]
   eq.append({'message':name,'pair_index':j,'plaintext_positions':[2*j,2*j+1],
    'raw_cipher_indices':[2*j+1,2*j+2],
    'features':p[2*j:2*j+2]+previous+[1],'y':y[2*j:2*j+2]})
 return eq


def partial_check(p,ys,key):
 checks=[]
 if len(p)%2:
  i=len(p)-1
  for name,y in ys.items():
   previous=y[i-2:i] if i else [0,0]
   x=reverse(y[i:i+2],previous,key)
   checks.append({'message':name,'known_plaintext_position':i,'expected':p[i],
    'actual':x[0],'unknown_mate_not_compared':x[1],
    'consumed_raw_cipher_indices':[i+1,i+2],
    'previous_actual_pair':previous,'matches':x[0]==p[i]})
 return checks


def body_check(p,y,key):
 if len(p)<=15: return True
 z=encrypt(p[14:],key,y[12:14])
 return z[0]==y[14] and z[1:]==y[15:]


def oracle_reverse(y,previous,key):
 m,n,b=key
 d=(m[0][0]*m[1][1]-m[0][1]*m[1][0])%83
 k=next(i for i in range(1,83) if i*d%83==1)
 a=(y[0]-n[0][0]*previous[0]-n[0][1]*previous[1]-b[0])%83
 c=(y[1]-n[1][0]*previous[0]-n[1][1]*previous[1]-b[1])%83
 return [k*(m[1][1]*a-m[0][1]*c)%83,k*(-m[1][0]*a+m[0][0]*c)%83]


def oracle_encrypt(p,key):
 m,n,b=key
 def f(x,z):
  return [(m[0][0]*x[0]+m[0][1]*x[1]+n[0][0]*z[0]+n[0][1]*z[1]+b[0])%83,
          (m[1][0]*x[0]+m[1][1]*x[1]+n[1][0]*z[0]+n[1][1]*z[1]+b[1])%83]
 result=[]; previous=[0,0]; end=len(p) if len(p)%2==0 else len(p)-3
 for i in range(0,end,2):
  previous=f([p[i],p[i+1]],previous); result.extend(previous)
 if len(p)%2:
  u=f([p[-3],p[-2]],previous); v=f([p[-1],u[1]],u)
  result.extend([v[0],v[1],u[0]])
 return result


def controls(alphabets):
 book=next(a['characters'] for a in alphabets if a['id']=='P83-015')
 plans=[
 ([[1,0],[0,1]],[[1,0],[0,1]],[1,2],'THIS IS A KNOWN MESSAGE. ',40),
 ([[1,1],[0,1]],[[1,0],[1,1]],[7,11],'TÄMÄ ON TUNNETTU VIESTI. ',41),
 ([[2,0],[0,3]],[[0,1],[1,0]],[19,23],'HYVÄÄ PÄIVÄÄ, ETSIJÄ! ',42),
 ([[1,2],[3,7]],[[2,0],[1,1]],[31,45],'WELCOME TO THE WORLD. ',43)]
 target=[[0,0],[1,0],[0,1],[0,0],[0,1]]
 fixtures=[]; totals=Counter()
 for ci,(m,n,b,text,length) in enumerate(plans,1):
  key=[m,n,b]; prefix=[]; previous=[0,0]
  for y in target:
   prefix.extend(oracle_reverse(y,previous,key)); previous=y
  suffix=[book.index(c) for c in text]
  source=prefix+(suffix*8)
  ys={}; ps={}
  for j in range(3):
   p=source[:length+j]; y=oracle_encrypt(p,key)
   assert y[:10]==sum(target,[])
   assert encrypt(p,key)==y and decrypt(y,key)==p
   parsed=[book.index(c) for c in ''.join(book[v] for v in p)]
   assert encrypt(parsed,key)==y and body_check(parsed,y,key)
   assert encrypt(p,key)==encrypt(p,key)
   ys['control'+str(j)]=y; ps['control'+str(j)]=p
   assert len(p)==len(y)
   corrupt=y[:]; corrupt[-1]=(corrupt[-1]+1)%83
   assert decrypt(corrupt,key)!=p and encrypt(p,key)!=corrupt
   totals['full_texts_recovered']+=1
   totals['ordinary_full_reencryptions']+=1
   totals['ordinary_carried_body_reencryptions']+=1
   fixtures.append({'control':ci,'message':j,'metadata_c0':(7*ci+j)%83,
    'key':key,'plaintext':''.join(book[v] for v in p),
    'plaintext_indices':p,'ciphertext':y,'plaintext_header15':p[:15],
    'plaintext_body':p[15:],'target_first_five_pairs':target})
  crib=source[:13]
  result=fit(equations_for(crib,ys))
  assert result['status']=='IDENTIFIED' and result['key']==key
  assert result['basis_equation_indices']==list(range(5))
  assert all(v['matches'] for v in partial_check(crib,ys,key))
  totals['exact_complete_keys_recovered']+=1
  for i in range(83):
   for p in ([i,(2*i)%83],[i,82-i,(i+7)%83]):
    y=oracle_encrypt(p,key)
    assert encrypt(p,key)==y and decrypt(y,key)==p
    totals['tiny_length2_or3_oracle_roundtrips']+=1
  assert encrypt([],key)==[] and decrypt([],key)==[]
  for fn in (encrypt,decrypt):
   try: fn([1],key)
   except ValueError: pass
   else: raise AssertionError('singleton accepted')
  totals['empty_and_singleton_boundaries']+=1
  assert decrypt(ys['control0'],key)==ps['control0']
 for d in range(1,83):
  z=next(i for i in range(1,83) if d*i%83==1)
  assert z==pow(d,-1,83)
  totals['independent_field_inverse_checks']+=1
 features=[[0,0,0,0,1],[1,0,0,0,1],[0,1,0,0,1],
           [0,0,1,0,1],[0,0,0,1,1]]
 def synthetic_equations(key):
  return [{'features':f,'y':forward(f[:2],f[2:4],key),
           'message':'fixture','pair_index':i} for i,f in enumerate(features)]
 key=[plans[0][0],plans[0][1],plans[0][2]]
 rows=synthetic_equations(key)
 assert fit(rows[:4])['status']=='UNIDENTIFIED'
 contrad=rows[:4]+[{'features':features[0], 'y':[(rows[0]['y'][0]+1)%83,rows[0]['y'][1]]}]
 assert fit(contrad)['status']=='AUGMENTED_CONTRADICTION'
 assert fit(rows+[{'features':features[0],'y':[(rows[0]['y'][0]+1)%83,rows[0]['y'][1]]}])['status']=='AUGMENTED_CONTRADICTION'
 singular_m=[[[1,2],[2,4]],[[1,0],[0,1]],[3,7]]
 singular_t=[[[1,0],[0,1]],[[0,0],[0,82]],[3,7]]
 assert fit(synthetic_equations(singular_m))['status']=='SINGULAR_M'
 assert fit(synthetic_equations(singular_t))['status']=='SINGULAR_T'
 for k in (singular_m,singular_t):
  try: encrypt([0,1],k)
  except ValueError: pass
  else: raise AssertionError('inadmissible key')
 # N=0 analytical subfamily equality checked against an independent formula,
 # not by importing the previous source or executing its CLI.
 zero=[[[1,2],[3,7]],[[0,0],[0,0]],[5,9]]
 x=[1,2,3]
 u=[(1+4+5)%83,(3+14+9)%83]
 v=[(3+2*u[1]+5)%83,(9+7*u[1]+9)%83]
 assert encrypt(x,zero)==v+[u[0]]
 totals['rank_gap_inconsistent_singularM_singularT_fixtures']=5
 totals['zero_feedback_exact_tail_subfamily_fixture']=1
 return {'status':'PASS','four_predeclared_keys':[[p[0],p[1],p[2]] for p in plans],
  'alphabet':'P83-015','target_prefix':target,'suffixes':[p[3] for p in plans],
  'base_lengths':[p[4] for p in plans], 'counts':dict(totals),
  'rank_guarantee':'regressors are invertibly related to(current target y,previous y,1); target 0,e1,e2,0,e2 gives rank5',
  'controls_are_not_actual_cribs':True,
  'partial_known_coordinate':'all4 exact recovered keys checked on13-symbol known prefix',
  'body_boundary':'p14 retained, previous actual pair c13,c14; first context output c15 separately checked',
  'no_published_vector_claim':True},fixtures


def metadata(root):
 data={}; pins=[]
 for rel in META:
  path=root/rel; raw=path.read_bytes()
  if rel in PINS: assert sha(raw)==PINS[rel],rel
  pins.append(pin(path,rel)); data[rel]=raw
 original=json.loads(data[META[6]].decode('utf-8-sig'))
 supplemental=json.loads(data[META[7]].decode('utf-8-sig'))
 assert len(original['alphabets'])==29 and len(supplemental['alphabets'])==1
 alphabets=original['alphabets']+supplemental['alphabets']
 assert [a['id'] for a in alphabets]==['P83-%03d'%i for i in range(1,31)]
 for a in alphabets:
  p=a['characters']; assert len(p)==len(set(p))==83
  assert a['codepoints']==['U+%04X'%ord(c) for c in p]
  assert a['UTF8_sha256']==sha(p.encode('utf-8'))
 assert len(set(a['characters'] for a in alphabets))==30
 soc=json.loads(data[META[8]].decode('utf-8-sig'))['cribs']
 koc=json.loads(data[META[9]].decode('utf-8-sig'))['cribs']
 assert len(soc)==38 and len(koc)==288
 for c in soc+koc:
  assert c['length_codepoints']==len(c['text'])
  assert c['UTF8_sha256']==sha(c['text'].encode('utf-8'))
  assert set(c['eligible_alphabet_ids'])<=set(a['id'] for a in alphabets)
 for c in koc:
  assert c['group'] in ('G24','G20')
  assert c['capacity']==dict((g,cap) for g,ns,cap in GROUPS)[c['group']]
 note=data[META[4]].decode('utf-8-sig')
 gen=[]
 for gid,text in GEN:
  line=next(s for s in note.splitlines() if re.match(r'\|\s*'+gid+r'\s*\|',s))
  assert line.split('|')[3].strip()==text
  gen.append({'id':gid,'text':text,'length_codepoints':len(text),
              'UTF8_sha256':sha(text.encode('utf-8')),'provenance':'GENERATED GUESS'})
 old=load(root/META[12]); old_inputs=load(root/META[11])
 assert old['status']=='NOTHING' and old['counts']['whole_crib_contradictions']==1056
 assert old['counts']['candidate_tuples']==2204
 source_pin=old['source_pin']; actual=pin(root/META[10],META[10])
 assert source_pin['sha256'] in (actual['sha256'],actual['canonical_LF_sha256'])
 oldp={p['path']:p for p in old_inputs['source_inputs']}
 for rel in (META[6],META[8]): assert oldp[rel]['sha256']==PINS[rel]
 return data,pins,alphabets,soc,gen,koc,old


def write_gzip_json(path,obj):
 with path.open('wb') as raw:
  with gzip.GzipFile(filename='',mode='wb',fileobj=raw,mtime=0) as z:
   z.write((json.dumps(obj,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8'))


def script_pin():
 return pin(pathlib.Path(__file__).resolve(),'scripts/tier1_crib_affine_feedback_digraph.py')


def prepare(root,out):
 if out.exists() and any(out.iterdir()): raise ValueError('fresh output directory required')
 data,pins,alphabets,soc,gen,koc,old=metadata(root)
 ctr,fixtures=controls(alphabets)
 out.mkdir(parents=True,exist_ok=True); (out/'generated').mkdir()
 source=pathlib.Path(__file__).read_bytes()
 (out/'generated/EXECUTED_SOURCE.py').write_bytes(source)
 for i,rel in enumerate(META):
  dest='generated/INPUT_%02d_%s'%(i,pathlib.Path(rel).name)
  (out/dest).write_bytes(data[rel]); pins[i]['snapshot']=dest
 write_gzip_json(out/'generated/CONTROL_FIXTURES.json.gz',fixtures)
 dump(out/'CONTROLS.json',ctr)
 dump(out/'INPUTS.json',{'schema':'affine_feedback_digraph83_inputs_v1','status':'CONTROLS_PASS_BEFORE_EYE',
  'prepared_utc':datetime.now(timezone.utc).isoformat(),'rule':RULE,'source':script_pin(),
  'input_metadata':pins,'conditional_eye_input':{'path':EYE,'sha256':EYE_SHA},
  'schema_eye':'ordered dict.messages keys east1,west1,east2,west2,east3,west3,east4,west4,east5; record.values ints0..82',
  'prior_receipt_scope':{'path':META[12],'source':META[10], 'N_zero_only':True,
   'old_alphabets':29,'old_SOC_cribs':38,'old_eligible_contradictions':1056,
   'GEN_KOC_not_covered':True,'full_N_family_not_precluded':True},
  'nominal_tuples':30*((38+8)*2+288),'alphabet_count':30,'source_counts':{'SOC':38,'GEN':8,'KOC':288},
  'controls':ctr['counts'],'settings_after_eye_changes_permitted':False,
  'no_old_source_executed':True,'all9_previously_exposed':True})
 print(json.dumps({'milestone':'PREPARED_CONTROLS_PASS','source':script_pin(),
                   'controls':ctr['counts'],'output':str(out)},ensure_ascii=False))


def verify_execution_source(out):
 inputs=load(out/'INPUTS.json')
 assert script_pin()['sha256']==inputs['source']['sha256']
 assert pin(out/'generated/EXECUTED_SOURCE.py')['sha256']==inputs['source']['sha256']
 return inputs


def messages(root):
 path=root/EYE; raw=path.read_bytes(); assert sha(raw)==EYE_SHA
 d=json.loads(raw.decode('utf-8-sig'))
 assert isinstance(d['messages'],dict) and list(d['messages'])==NAMES
 values={}
 for name,length in zip(NAMES,LENGTHS):
  record=d['messages'][name]; y=record['values']
  assert len(y)==length and all(type(v) is int and 0<=v<83 for v in y)
  values[name]=y
 assert set(sum(values.values(),[]))==set(range(83))
 return values,pin(path,EYE)


def candidate_plaintexts(cid,key,alphabet,raw_messages):
 result=[]; book=alphabet['characters']
 for name,raw in raw_messages.items():
  y=raw[1:]; p=decrypt(y,key)
  text=''.join(book[v] for v in p)
  parsed=[book.index(ch) for ch in text]
  full=encrypt(parsed,key)==y
  carried=body_check(parsed,y,key)
  assert full and carried and len(text)==len(raw)-1
  result.append({'candidate':cid,'message':name,'metadata_c0':raw[0],
   'raw_values':raw,'plaintext':text,'header15':text[:15],'body':text[15:],
   'plaintext_indices':p,'decoded_characters':len(p), 'tail_residue':len(p)%2,
   'ordinary_from_text_full_reencryption':full,
   'ordinary_from_text_context_body_reencryption':carried,
   'numerical_wire_replay':encrypt(p,key)==y,'UNKNOWN_slots':0})
 return result


def run(root,out):
 inputs=verify_execution_source(out)
 if (out/'generated/ATTEMPTS.jsonl.gz').exists(): raise ValueError('run is single-use')
 _,current_pins,alphabets,soc,gen,koc,old=metadata(root)
 original={p['path']:p['sha256'] for p in inputs['input_metadata']}
 assert all(p['sha256']==original[p['path']] for p in current_pins)
 assert load(out/'CONTROLS.json')['status']=='PASS'
 raw,eye_pin=messages(root)  # First actual numerical input access, after controls.
 dump(out/'generated/ACTUAL_ACCESS.json',{'accessed_utc':datetime.now(timezone.utc).isoformat(),
  'eye_pin':eye_pin,'source_before':script_pin(),'controls_before_access':'PASS',
  'all9_already_exposed':True,'immutable_source_expected':True})
 group_map={g:(names,capacity) for g,names,capacity in GROUPS}
 hypotheses=[]
 for source,packet in [('SOC',soc),('GEN',gen)]:
  for c in packet:
   for group,names,cap in GROUPS: hypotheses.append((source,c,group,names,cap))
 for c in koc:
  names,cap=group_map[c['group']]
  hypotheses.append(('KOC',c,c['group'],names,cap))
 assert len(hypotheses)==380
 totals=Counter(); sources={s:Counter() for s in ('SOC','GEN','KOC')}
 by_alpha={a['id']:Counter() for a in alphabets}
 candidates=[]; seen={}; transcripts=[]; rows_small=[]
 path=out/'generated/ATTEMPTS.jsonl.gz'
 with path.open('wb') as binary:
  with gzip.GzipFile(filename='',mode='wb',fileobj=binary,mtime=0) as stream:
   for alphabet in alphabets:
    book=alphabet['characters']; a_id=alphabet['id']
    for source,c,group,names,capacity in hypotheses:
     tid='FDG-%05d'%(totals['nominal_tuples']+1)
     totals['nominal_tuples']+=1; sources[source]['nominal_tuples']+=1
     text=c['text']; missing=[{'position':i,'character':ch,'codepoint':'U+%04X'%ord(ch)}
                             for i,ch in enumerate(text) if ch not in book]
     row={'id':tid,'alphabet':a_id,'alphabet_UTF8_sha256':alphabet['UTF8_sha256'],
      'source':source,'crib_id':c['id'],'crib_text':text,'crib_UTF8_sha256':sha(text.encode('utf-8')),
      'source_instance_ids':c.get('source_instance_ids',[]),'source_case_aliases':c.get('case_aliases',[]),
      'group':group,'group_members':names,'group_shared_c1_capacity':capacity,
      'crib_length':len(text),'frame':FRAME,'rule':RULE,
      'unsupported_slots':missing,'overlength':len(text)>capacity,
      'available_full_pair_equations':3*(len(text)//2),
      'available_full_scalar_equations':6*(len(text)//2),
      'available_partial_known_coordinates':3*(len(text)%2),
      'evaluated_full_pair_equations':0,'evaluated_partial_known_coordinates':0}
     if source!='GEN' and a_id!='P83-030':
      assert (not missing)==(a_id in c['eligible_alphabet_ids'])
     if missing or len(text)>capacity:
      row['status']='CAPACITY_SKIP'
      totals['capacity_skips']+=1; sources[source]['capacity_skips']+=1
      totals['unsupported_tuples']+=bool(missing)
      totals['overlength_tuples']+=len(text)>capacity
     else:
      totals['eligible_tuples']+=1; sources[source]['eligible_tuples']+=1
      ys={name:raw[name][1:] for name in names}
      p=[book.index(ch) for ch in text]
      row['plaintext_indices']=p
      overlaps=[]
      for name,y in ys.items():
       end=len(y) if len(y)%2==0 else len(y)-3
       if len(p)+len(p)%2>end: overlaps.append({'message':name,'ordinary_end':end})
      if overlaps:
       row.update(status='PREFIX_TAIL_OVERLAP_UNCLEAR',overlaps=overlaps)
      else:
       equations=equations_for(p,ys); result=fit(equations)
       row.update(result); row['equations']=equations
       row['evaluated_full_pair_equations']=len(equations)
       totals['new_full_feedback_system_checks']+=1
       sources[source]['new_full_feedback_system_checks']+=1
       totals['full_pair_equations_available']+=len(equations)
       totals['full_pair_equations_evaluated']+=len(equations)
       totals['partial_known_coordinates_available']+=3*(len(p)%2)
       if result['status']=='IDENTIFIED':
        key=result['key']
        if source=='SOC' and a_id!='P83-030' and not any(sum(key[1],[])):
         row['status']='PRIOR_SOC_N_ZERO_PRECLUDED'
         row['prior_receipt']=META[12]
         row['prior_scope']='matching old29/SOC38/phase/tail; zero new N=0-only transforms or plaintext reads'
         totals['prior_N_zero_receipt_reuses']+=1
         sources[source]['prior_N_zero_receipt_reuses']+=1
        else:
         partial=partial_check(p,ys,key); row['partial_checks']=partial
         row['evaluated_partial_known_coordinates']=len(partial)
         totals['partial_known_coordinates_evaluated']+=len(partial)
         outside=sum(v['consumed_raw_cipher_indices'][-1]>capacity for v in partial)
         totals['partial_checks_consuming_beyond_shared_capacity']+=outside
         if not all(v['matches'] for v in partial):
          row['status']='PARTIAL_CONTRADICTION'
          row['first_partial_contradiction']=next(v for v in partial if not v['matches'])
         else:
          row['status']='COMPLETE_CRIB_HIT'
          signature=json.dumps([book,key,FRAME,RULE['odd_tail']],ensure_ascii=False,separators=(',',':'))
          if signature in seen:
           candidate=seen[signature]; candidate['origins'].append(tid)
           row['candidate_id']=candidate['id']; row['candidate_alias']=True
          else:
           cid='FDGC-%03d'%(len(candidates)+1)
           candidate={'id':cid,'alphabet':a_id,'key':key,'T':tail_matrix(key),
                      'origins':[tid],'frame':FRAME,'tail':RULE['odd_tail']}
           seen[signature]=candidate; candidates.append(candidate)
           transcripts.extend(candidate_plaintexts(cid,key,alphabet,raw))
           row['candidate_id']=cid; row['candidate_alias']=False
      totals[row['status']]+=1; sources[source][row['status']]+=1
     by_alpha[a_id][row['status']]+=1
     if row['status']=='CAPACITY_SKIP':
      sources[source]['CAPACITY_SKIP']+=1; totals['CAPACITY_SKIP']+=1
     rows_small.append({'id':tid,'alphabet':a_id,'source':source,'crib':c['id'],
                        'group':group,'status':row['status'],'rank':row.get('rank')})
     stream.write((json.dumps(row,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8'))
 assert totals['nominal_tuples']==11400
 assert totals['full_pair_equations_available']==totals['full_pair_equations_evaluated']
 assert script_pin()['sha256']==inputs['source']['sha256']
 write_gzip_json(out/'generated/CANDIDATES.json.gz',candidates)
 write_gzip_json(out/'generated/TRANSCRIPTS.json.gz',transcripts)
 write_gzip_json(out/'generated/ROW_INDEX.json.gz',rows_small)
 dump(out/'generated/INSPECTION.json',{'read_candidate_ids':[],'full_outputs_actually_read':0,
  'header_outputs_actually_read':0,'body_outputs_actually_read':0,'coherent_candidates':[]})
 dump(out/'generated/RUN_COUNTS.json',{'counts':dict(totals),'by_source':{s:dict(v) for s,v in sources.items()},
  'by_alphabet':{a:dict(v) for a,v in by_alpha.items()},'deduplicated_complete_keys':len(candidates),
  'complete_key_alias_origins':sum(len(c['origins'])-1 for c in candidates),
  'full_message_decodings':len(transcripts),
  'full_decoded_characters':sum(t['decoded_characters'] for t in transcripts),
  'ordinary_from_text_full_reencryptions':sum(t['ordinary_from_text_full_reencryption'] for t in transcripts),
  'ordinary_from_text_carried_body_reencryptions':sum(t['ordinary_from_text_context_body_reencryption'] for t in transcripts),
  'numerical_wire_replays':sum(t['numerical_wire_replay'] for t in transcripts),
  'UNKNOWN_slots':sum(t['UNKNOWN_slots'] for t in transcripts),
  'eye_pin':eye_pin,'source_after_run':script_pin(),'source_immutable':True})
 print(json.dumps({'milestone':'RUN_COMPLETE','counts':dict(totals),
  'deduplicated_complete_keys':len(candidates),'full_message_decodings':len(transcripts),
  'reading_required':len(transcripts)},ensure_ascii=False))


def gzload(path):
 with gzip.open(path,'rt',encoding='utf-8') as f: return json.load(f)


def show(out,start,stop):
 verify_execution_source(out)
 candidates=gzload(out/'generated/CANDIDATES.json.gz')
 ts=gzload(out/'generated/TRANSCRIPTS.json.gz')
 for c in candidates[start:stop]:
  print('CANDIDATE',json.dumps(c,ensure_ascii=False))
  for t in ts:
   if t['candidate']!=c['id']: continue
   print(t['message'],'FULL',json.dumps(t['plaintext'],ensure_ascii=False))
   print('HEADER15',json.dumps(t['header15'],ensure_ascii=False),'BODY',json.dumps(t['body'],ensure_ascii=False))
   print('ORDINARY_FULL_BODY_WIRE',t['ordinary_from_text_full_reencryption'],
         t['ordinary_from_text_context_body_reencryption'],t['numerical_wire_replay'])


def mark(out,ids,signal):
 verify_execution_source(out)
 candidates=gzload(out/'generated/CANDIDATES.json.gz')
 known={c['id'] for c in candidates}; inspected=load(out/'generated/INSPECTION.json')
 values=ids.split(',') if ids else []
 assert set(values)<=known
 inspected['read_candidate_ids']=sorted(set(inspected['read_candidate_ids'])|set(values))
 count=len(inspected['read_candidate_ids'])*9
 for field in ('full_outputs_actually_read','header_outputs_actually_read','body_outputs_actually_read'):
  inspected[field]=count
 if signal: inspected['coherent_candidates']=sorted(set(inspected['coherent_candidates'])|set(values))
 inspected['manual_mark_after_actual_display']=True
 dump(out/'generated/INSPECTION.json',inspected)


def finalize(out):
 inputs=verify_execution_source(out); run_counts=load(out/'generated/RUN_COUNTS.json')
 reading=load(out/'generated/INSPECTION.json'); ctr=load(out/'CONTROLS.json')
 counts=run_counts['counts']; nkeys=run_counts['deduplicated_complete_keys']
 unread=nkeys-len(reading['read_candidate_ids'])
 unresolved=counts.get('UNIDENTIFIED',0)+counts.get('PREFIX_TAIL_OVERLAP_UNCLEAR',0)
 status='SIGNAL' if reading['coherent_candidates'] else ('UNCLEAR' if unread or unresolved else 'NOTHING')
 generated=[]
 # Owned generated directory only: its exact artifact names are produced by this script.
 artifacts=['EXECUTED_SOURCE.py','CONTROL_FIXTURES.json.gz','ACTUAL_ACCESS.json',
  'ATTEMPTS.jsonl.gz','CANDIDATES.json.gz','TRANSCRIPTS.json.gz','ROW_INDEX.json.gz',
  'INSPECTION.json','RUN_COUNTS.json']
 artifacts+=['INPUT_%02d_%s'%(i,pathlib.Path(rel).name) for i,rel in enumerate(META)]
 for name in artifacts: generated.append(pin(out/'generated'/name,'generated/'+name))
 result={'schema':'affine_ciphertext_feedback_digraph83_result_v1',
  'date':datetime.now(timezone.utc).isoformat(),'status':status,'is_SIGNAL':status=='SIGNAL',
  'rule':RULE,**run_counts,'controls':ctr['counts'],'reading':reading,
  'unread_complete_keys':unread,'unidentified_or_overlap_tuples':unresolved,
  'prior_scope':'N=0 old29/SOC38 only; no GEN/KOC or unrestrictedN exclusion inferred',
  'new_pairs_vs_old_scope':'new full feedback systems; zero previous CLI runs; any N0 metadata reuse separately counted',
  'reading_limit':'unidentified systems and unread candidates remain UNCLEAR; no family exclusion',
  'historical_supplied_word_pair_credit':0,'metadata_inputs_outside_allowlist':[],
  'source_pin':script_pin(),'executed_snapshot':'generated/EXECUTED_SOURCE.py',
  'generated_manifest':generated,
  'regeneration':'see SCOPE_REGEN.md; Python standard library only, fresh out; seed none',
  'source_changes_after_actual_access':False,'all9_already_exposed':True,
  'editing_stopped_on_handoff':True}
 dump(out/'RESULT.json',result)
 dump(out/'READING.json',{'status':'ALL_COMPLETE_CANDIDATES_READ' if not unread else 'UNREAD_REMAIN',
                         **reading,'unread_complete_keys':unread})
 lines=['# Affine ciphertext-feedback digraph83 literal crib rows','',
  'Full per-tuple assumptions, equations, matrices, source origins and witnesses: generated/ATTEMPTS.jsonl.gz.',
  'One shared complete key per hypothesis; no missing key completion. This table aggregates actual literal tuples, not independent confirmation.','',
  '| Alphabet | Source | Nominal | Capacity | Augmented contradiction | Unidentified | Singular M/T | Partial contradiction | Complete hits |',
  '|---|---|---:|---:|---:|---:|---:|---:|---:|']
 index=gzload(out/'generated/ROW_INDEX.json.gz')
 for aid in ['P83-%03d'%i for i in range(1,31)]:
  for source in ('SOC','GEN','KOC'):
   rows=[r for r in index if r['alphabet']==aid and r['source']==source]
   q=Counter(r['status'] for r in rows)
   lines.append('| %s | %s | %d | %d | %d | %d | %d | %d | %d |'%(aid,source,len(rows),q['CAPACITY_SKIP'],
    q['AUGMENTED_CONTRADICTION'],q['UNIDENTIFIED'],q['SINGULAR_M']+q['SINGULAR_T'],q['PARTIAL_CONTRADICTION'],q['COMPLETE_CRIB_HIT']))
 (out/'KEY_TRIAL_ROWS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')
 regen='''# Scope and fresh regeneration

Run from a repository with the exact input pins restored. No network is used.
Dependencies: Python3 standard library. No random seed or optimization.
FRESH_OUTPUT is a NEW empty package directory; historical output overwriting is rejected.

```powershell
python scripts/tier1_crib_affine_feedback_digraph.py --root . --out results/FRESH_OUTPUT --stage prepare
python scripts/tier1_crib_affine_feedback_digraph.py --root . --out results/FRESH_OUTPUT --stage run
python scripts/tier1_crib_affine_feedback_digraph.py --root . --out results/FRESH_OUTPUT --stage show --start 0 --stop 9999
# Mark only candidate IDs actually read, preserving every full/header/body character:
python scripts/tier1_crib_affine_feedback_digraph.py --root . --out results/FRESH_OUTPUT --stage mark --ids FDGC-001
python scripts/tier1_crib_affine_feedback_digraph.py --root . --out results/FRESH_OUTPUT --stage finalize
```

If zero complete hits occur, omit show/mark. No readability credit is granted for undisplayed text.
Regeneration must retain the original metadata snapshot pins, especially mutable instruction/ledger files.
The script pins its exact executed source before actual access and rejects source edits in subsequent stages.
All generated manifest paths are package-relative; gzip hashes refer to raw compressed bytes only.
Metadata allowlist: INPUTS.json input_metadata; conditional actual input only data/derived/messages.json.

Odd terminal mode requires det(M) and det(T) nonzero. It retains all symbols without filler/drop/padding.
Header15 straddles a pair: ordinary body reencryption retains p14 and previous actual pair c13,c14,
checks c15 separately, then c16 onward. Prefix final known half uses actual observed mate.
Repeated shared group equations do not establish independent evidence. Canonical labels unchanged.
N=0 equals the old SOC affine-digraph scope only; unrestricted pair feedback, GEN and KOC are not
excluded by that earlier receipt. No old source was imported/executed. Scalar adjacent two-tap feedback
and static trigraph are analytically different. No no-repeat guarantee/Noita attribution/isomorphism,
flatness/mod101 explanation, null/p-value/fitted solver or historical word-pair credit is claimed.
'''
 (out/'SCOPE_REGEN.md').write_text(regen,encoding='utf-8',newline='\n')
 print(json.dumps({'status':status,'source':script_pin(),
  'compact_files':[pin(out/name,name) for name in ['INPUTS.json','RESULT.json','CONTROLS.json','KEY_TRIAL_ROWS.md','READING.json','SCOPE_REGEN.md']],
  'manifest_entries':len(generated),'unread_complete_keys':unread},ensure_ascii=False))


def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('--root',type=pathlib.Path,required=True)
 parser.add_argument('--out',type=pathlib.Path,required=True)
 parser.add_argument('--stage',choices=['prepare','run','show','mark','finalize'],required=True)
 parser.add_argument('--start',type=int,default=0); parser.add_argument('--stop',type=int,default=10)
 parser.add_argument('--ids',default=''); parser.add_argument('--signal',action='store_true')
 a=parser.parse_args(); root=a.root.resolve(); out=a.out.resolve()
 if a.stage=='prepare': prepare(root,out)
 elif a.stage=='run': run(root,out)
 elif a.stage=='show': show(out,a.start,a.stop)
 elif a.stage=='mark': mark(out,a.ids,a.signal)
 else: finalize(out)


if __name__=='__main__':
 main()
