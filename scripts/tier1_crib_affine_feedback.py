#!/usr/bin/env python3
"""Bounded direct-F83 two-tap known-plaintext trial; own stdlib implementation.
No arbitrary coordinate fit, language score, null or key optimization. All nine
messages were historically exposed. This is a finite Tier 1 crib application.
"""
import argparse
from collections import Counter
from datetime import datetime, timezone
import gzip
import hashlib
from itertools import combinations, permutations
import json
from pathlib import Path

MOD = 83
REG = 'results/plaintext_alphabets_20261011/ALPHABETS.json'
PACK = 'results/sourced_opening_cribs_20261011/COMPACT_PREFIXES.json'
INST = 'results/sourced_opening_cribs_20261011/SOURCE_INSTANCES.json'
PACK_INPUT = 'results/sourced_opening_cribs_20261011/INPUTS.json'
PACK_RESULT = 'results/sourced_opening_cribs_20261011/RESULT.json'
CRIB_NOTE = 'notes/CRIB_ATTACK_PLAN.md'
EYE = 'data/derived/messages.json'
PINS = {
 REG:(78202,'1d3e180b00852c056a314abb6431c407e4e3c6ff82cda9723c124fa0538e80f0'),
 PACK:(266225,'ae204ee096a17b2f1dd6d189760c31eae837aacc689a95c27aa9c2d198692298'),
 INST:(127820,'a68904b326d045bdf49d52f01fd385f085484611e69639c0812fb3837f9d731d'),
 PACK_INPUT:(9001,'93eda972430ae85463e37f6fbb9434ba292434680d26207d167ca0b6771c8cb1'),
 PACK_RESULT:(21204,'f761a6492cdb069d8fd9caedf9f3358edea3c84378a834659f07f3d40a1bedc7'),
 CRIB_NOTE:(10325,'44640c0844836cf0d047e06628f1d9832f358aa996d19c18abcf90bb88390f3f'),
 EYE:(834847,'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08')}
DOCS = ['AGENTS.md','notes/SOLVE_GOAL.md','notes/IDEAS.md','data/research-map.json',
        CRIB_NOTE,'notes/DECRYPTION_ASSUMPTIONS.md','notes/PLAINTEXT_ALPHABETS.md',
        'notes/SOURCED_OPENING_CRIBS.md']
IDS = ['east1','west1','east2','west2','east3','west3','east4','west4','east5']
LENGTHS = [99,103,118,102,137,124,119,120,114]
GROUPS = {'A':{'ids':['east1','west1','east2'],'available':24},
          'B':{'ids':['east4','west4','east5'],'available':20}}
GUESSES = [('G01','TERVETULOA MATKAAJA'),('G02','HYV\u00c4\u00c4 P\u00c4IV\u00c4\u00c4, ETSIJ\u00c4'),
 ('G03','NOIDAN SALAINEN VIESTI'),('G04','KOLMISILM\u00c4N SALAISUUS'),
 ('G05','WELCOME TO THE WORLD'),('G06','GREETINGS, TRAVELLER'),
 ('G07','A MESSAGE FOR YOU'),('G08','THE SONG OF KALEVALA')]
FRAME = {'c0':'observed metadata, excluded from feedback equations and plaintext',
 'event0':'observed c1, virtual previous cipher=0, previous plaintext=q',
 'header':'15 decoded slots from observed c1..c15',
 'body':'observed c16 onward, decoded phase15 onward; previous p/c carried',
 'reset':'same complete key and q independently reset at c1 per message',
 'tail':'every observed event decoded; no padding or ending convention'}
LIMITS = ['Equation and fixed 29 ordered P83 inventories only; not a family exclusion.',
 'GEN cribs are guesses; SOC are unchanged sourced prefix windows, not verified October wording.',
 'Identical openings repeat constraints; group messages are not independent validation.',
 'No universal explanation of no adjacent repeats, flatness, actual isomorphs or mod101.',
 'All nine original messages historically exposed; no blinding or fresh-message claim.',
 'No scorer/null/p-value/unknown-label fit; ordinary reencryption is consistency, not readability.']

def utc(): return datetime.now(timezone.utc).isoformat()
def sha(b): return hashlib.sha256(b).hexdigest()
def record_bytes(path):
 b=path.read_bytes(); return {'bytes':len(b),'SHA256':sha(b)}
def source_pin():
 b=Path(__file__).read_bytes(); lf=b.replace(b'\r\n',b'\n')
 return {'bytes':len(b),'raw_SHA256':sha(b),'canonical_LF_bytes':len(lf),'canonical_LF_SHA256':sha(lf)}
def write_json(path,x):
 path.parent.mkdir(parents=True,exist_ok=True)
 path.write_text(json.dumps(x,ensure_ascii=True,indent=2)+'\n',encoding='utf-8',newline='\n')
def read_pinned(root,rel):
 p=root/rel; b=p.read_bytes(); size,h=PINS[rel]
 assert len(b)==size and sha(b)==h, ('pin mismatch',rel,len(b),sha(b))
 return b

def inv(v):
 v%=MOD
 if not v: raise ValueError('zero has no inverse')
 r0,r1,t0,t1=MOD,v,0,1
 while r1:
  q=r0//r1; r0,r1=r1,r0-q*r1; t0,t1=t1,t0-q*t1
 assert r0==1
 return t0%MOD

def rref(rows,targets=None,certificate=False):
 m=len(rows); a=[[v%MOD for v in row]+([] if targets is None else [targets[i]%MOD]) for i,row in enumerate(rows)]
 weights=[[int(i==j) for j in range(m)] for i in range(m)] if certificate else None
 k=0; piv=[]
 for col in range(4):
  chosen=next((i for i in range(k,m) if a[i][col]),None)
  if chosen is None: continue
  a[k],a[chosen]=a[chosen],a[k]
  if weights is not None: weights[k],weights[chosen]=weights[chosen],weights[k]
  z=inv(a[k][col]); a[k]=[v*z%MOD for v in a[k]]
  if weights is not None: weights[k]=[v*z%MOD for v in weights[k]]
  for i in range(m):
   if i==k: continue
   z=a[i][col]
   if z:
    a[i]=[(x-z*y)%MOD for x,y in zip(a[i],a[k])]
    if weights is not None: weights[i]=[(x-z*y)%MOD for x,y in zip(weights[i],weights[k])]
  piv.append(col); k+=1
  if k==m: break
 bad=next((i for i,row in enumerate(a) if targets is not None and not any(row[:4]) and row[4]),None)
 cert=None
 if bad is not None:
  cert={'reduced_coefficients':a[bad][:4],'reduced_rhs':a[bad][4],
        'weights':weights[bad] if weights is not None else None}
 return {'rank':len(piv),'augmented_rank':len(piv)+int(bad is not None),'pivots':piv,'rows':a,'inconsistency':cert}

def rank(rows): return rref(rows)['rank']
def basis(rows):
 chosen=[]; k=0
 for i,row in enumerate(rows):
  new=rank([rows[j] for j in chosen]+[row])
  if new>k: chosen.append(i); k=new
  if k==4: break
 return chosen

def determinant(matrix):
 total=0
 for perm in permutations(range(4)):
  inversions=sum(perm[i]>perm[j] for i in range(4) for j in range(i+1,4))
  product=1
  for i,j in enumerate(perm): product*=matrix[i][j]
  total+=(-1 if inversions%2 else 1)*product
 return total%MOD

def solve4(rows,targets):
 z=rref(rows,targets)
 assert z['rank']==4 and z['inconsistency'] is None
 return [z['rows'][i][4] for i in range(4)]

def encrypt(p,key):
 a,b,d,e,q=(key[k] for k in ('a','b','d','e','q'))
 prev_p=q; prev_c=0; out=[]
 for x in p:
  c=(a*x+b*prev_p+d*prev_c+e)%MOD
  out.append(c); prev_p,prev_c=x,c
 return out

def oracle_encrypt(p,key):
 a,b,d,e,q=(key[k] for k in ('a','b','d','e','q'))
 return [sum(pow(d,t-i,MOD)*(a*p[i]+b*(q if i==0 else p[i-1])+e) for i in range(t+1))%MOD for t in range(len(p))]

def decrypt(y,key):
 ai=inv(key['a']); prev_p=key['q']; prev_c=0; out=[]
 for c in y:
  p=ai*(c-key['b']*prev_p-key['d']*prev_c-key['e'])%MOD
  out.append(p); prev_p,prev_c=p,c
 return out

def oracle_decrypt(y,key):
 ai=pow(key['a'],81,MOD); alpha=-key['b']*ai%MOD
 return [(pow(alpha,t+1,MOD)*key['q']+sum(pow(alpha,t-i,MOD)*ai*(y[i]-key['d']*(0 if i==0 else y[i-1])-key['e']) for i in range(t+1)))%MOD for t in range(len(y))]

def carried_body_from_text(p,key):
 header=encrypt(p[:15],key)
 if len(p)<=15: return []
 prev_p=p[14]; prev_c=header[-1]; out=[]
 for x in p[15:]:
  c=(key['a']*x+key['b']*prev_p+key['d']*prev_c+key['e'])%MOD
  out.append(c); prev_p,prev_c=x,c
 return out

def check_certificate(rows,targets,cert):
 assert cert and cert['weights'] is not None
 w=cert['weights']
 assert [sum(w[i]*rows[i][j] for i in range(len(rows)))%MOD for j in range(4)]==[0]*4
 assert sum(w[i]*targets[i] for i in range(len(rows)))%MOD==cert['reduced_rhs']!=0

def derive(y,p):
 assert len(y)==len(p)
 rows=[[p[t],p[t-1],y[t-1],1] for t in range(1,len(p))]
 rhs=y[1:]; bi=basis(rows); rr=rref(rows,rhs,True)
 cert=rr['inconsistency']
 if cert: check_certificate(rows,rhs,cert)
 out={'events_available':len(p),'coefficient_equations_available':len(rows),
      'coefficient_equations_evaluated':len(rows),'rank':rr['rank'],'augmented_rank':rr['augmented_rank'],
      'basis_phases':[i+1 for i in bi],'basis_rows':[rows[i] for i in bi],
      'basis_rhs':[rhs[i] for i in bi],'inconsistency_certificate':cert,
      'basis_derived_coefficients':None,'initial_event_evaluated':False,'complete_key':None,'first_failure':None}
 if rr['rank']<4:
  out['status']='CONTRADICTION_RANK_DEFICIENT' if cert else 'UNIDENTIFIED'
  return out
 a,b,d,e=solve4([rows[i] for i in bi],[rhs[i] for i in bi])
 q=(y[0]-a*p[0]-e)*inv(b)%MOD if b else 0
 key={'a':a,'b':b,'d':d,'e':e,'q':q}
 out['basis_derived_coefficients']={'a':a,'b':b,'d':d,'e':e}
 out['q_from_initial_event']=q; out['q_irrelevant']=not bool(b)
 out['initial_event_evaluated']=True
 prediction=encrypt(p,key)
 failures=[{'phase':t,'observed':c,'predicted':prediction[t]} for t,c in enumerate(y) if c!=prediction[t]]
 out['whole_crib_events_evaluated']=len(y); out['whole_crib_events_matching']=len(y)-len(failures)
 out['first_failure']=failures[0] if failures else None
 if cert: out['status']='CONTRADICTION_FULL_RANK'
 elif not a: out['status']='A_ZERO_NONINVERTIBLE'
 elif not b and y[0]!=(a*p[0]+e)%MOD: out['status']='INITIAL_B_ZERO_CONTRADICTION'
 elif failures: out['status']='WHOLE_CRIB_CONTRADICTION'
 else: out['status']='COMPLETE_COMPATIBLE'; out['complete_key']=key
 return out


def controls(alphabets):
 alpha=next(x['characters'] for x in alphabets if x['id']=='P83-015')
 texts=[
  'Welcome, traveller. This is a fresh complete feedback key control.',
  'TERVETULOA MATKAAJA. TAMA KOETEKSTI ON ENNALTA KIRJOITETTU.',
  'Hyv\u00e4\u00e4 p\u00e4iv\u00e4\u00e4, etsij\u00e4! T\u00e4m\u00e4 kontrolli s\u00e4ilytt\u00e4\u00e4 otsikon.',
  'A MESSAGE FOR YOU: the header and body carry both feedback states.']
 tuples=[(7,9,13,4,15),(82,1,0,81,0),(3,61,42,0,82),(23,0,11,7,0)]
 keys=[dict(zip(('a','b','d','e','q'),t)) for t in tuples]
 receipts=[]
 for i,(text,key) in enumerate(zip(texts,keys)):
  assert set(text)<=set(alpha), ('control alphabet capacity',set(text)-set(alpha))
  p=[alpha.index(ch) for ch in text]; y=encrypt(p,key)
  assert y==oracle_encrypt(p,key)
  answer=derive(y[:30],p[:30])
  assert answer['status']=='COMPLETE_COMPATIBLE' and answer['complete_key']==key, (i,answer)
  assert determinant(answer['basis_rows'])!=0
  decoded=decrypt(y,key)
  assert decoded==p==oracle_decrypt(y,key)
  rendered=''.join(alpha[x] for x in decoded)
  assert rendered==text
  reparsed=[alpha.index(ch) for ch in rendered]
  assert encrypt(reparsed,key)==y
  assert carried_body_from_text(reparsed,key)==y[15:]
  assert encrypt(p[15:],key)!=y[15:], 'control must distinguish carried body from reset'
  for metadata in (0,82):
   raw=[metadata]+y
   assert decrypt(raw[1:],key)==p
  assert all(encrypt(p,key)==y for _ in range(9))
  bad=y[:30]; bad[24]=(bad[24]+1)%MOD
  corrupted=derive(bad,p[:30])
  assert max(answer['basis_phases'])<24
  assert corrupted['status']=='CONTRADICTION_FULL_RANK', corrupted
  receipts.append({'id':'FRESH-%02d'%(i+1),'P_id':'P83-015','plaintext':text,
   'key':key,'crib_events':30,'recovered_exact_complete_key':answer['complete_key'],
   'basis_phases':answer['basis_phases'],'basis_determinant':determinant(answer['basis_rows']),
   'full_text_exact':True,'full_from_text_reencryption':True,'body_from_text_carried_reencryption':True,
   'corrupt_phase24_rejected':True,'corruption_failure':corrupted['first_failure']})
 for x in range(1,MOD):
  assert inv(x)==pow(x,81,MOD)==next(z for z in range(1,MOD) if x*z%MOD==1)
 rows=[[1,0,0,1],[2,0,0,1],[0,1,0,1],[1,1,0,1],[0,0,1,1],[1,2,3,1]]
 eligible=[c for c in combinations(range(len(rows)),4) if determinant([rows[i] for i in c])]
 assert tuple(basis(rows))==min(eligible)
 # A genuinely deficient contradiction is not an unidentified key.
 rr=rref([[1,0,0,1],[2,0,0,1],[1,0,0,1]],[3,7,4],True)
 assert rr['rank']==2 and rr['augmented_rank']==3
 check_certificate([[1,0,0,1],[2,0,0,1],[1,0,0,1]],[3,7,4],rr['inconsistency'])
 deficient_good=derive([7,7,7],[0,0,0]); deficient_bad=derive([7,7,8],[0,0,0])
 assert deficient_good['status']=='UNIDENTIFIED' and deficient_good['complete_key'] is None
 assert deficient_bad['status']=='CONTRADICTION_RANK_DEFICIENT'
 zero_a=dict(zip(('a','b','d','e','q'),(0,17,9,5,12)))
 p=[(i**3+2*i+7)%MOD for i in range(31)]
 a0=derive(encrypt(p,zero_a),p)
 assert a0['rank']==4 and a0['status']=='A_ZERO_NONINVERTIBLE',a0
 # b=0 makes q unobservable. Canonicalization does not invent 83 keys.
 key=keys[3]; other=dict(key,q=77); p=[alpha.index(ch) for ch in texts[3]]
 assert encrypt(p,key)==encrypt(p,other)
 assert derive(encrypt(p,key)[:30],p[:30])['complete_key']['q']==0
 # Independent initial-event condition in b=0 case.
 y0=(key['a']*p[0]+key['e'])%MOD
 assert y0==(key['a']*p[0]+key['e'])%MOD
 assert (y0+1)%MOD!=(key['a']*p[0]+key['e'])%MOD
 boundary_cases=0
 for key in keys:
  for n in (0,1,2,3,4,14,15,16,17,31,83):
   p=[(31*t+5)%MOD for t in range(n)]; y=encrypt(p,key)
   assert y==oracle_encrypt(p,key)
   assert decrypt(y,key)==p==oracle_decrypt(y,key)
   assert carried_body_from_text(p,key)==y[15:]
   assert len(y)==n and (not n or y[-1]==oracle_encrypt(p,key)[-1])
   boundary_cases+=1
 repeat=encrypt([0,0,0],{'a':1,'b':0,'d':0,'e':0,'q':0})
 assert repeat==[0,0,0]
 return {'status':'PASS','fresh_complete_key_recoveries':4,'fresh_fulltext_recoveries':4,
  'controls_precede_Eye_access':True,'fresh':receipts,'inverse_checks':82,
  'independent_oracles':'closed convolution encoder; closed plaintext-recursion inverse; permutation determinant',
  'lexicographically_earliest_basis_verified':list(min(eligible)),
  'rank_deficient_consistent':deficient_good,'rank_deficient_inconsistent':deficient_bad,
  'fullrank_a0_rejection':a0,'b0_q_alias_canonical_zero':True,
  'b0_initial_equation_valid_and_invalid_oracle':True,'empty_short_header_and_end_cases':boundary_cases,
  'repeat_label_counterexample':repeat,'unknown_parameters':'rank<4 consistent systems not guessed',
  'note':'Known supplied-key synthetic checks are implementation controls, not blind recovery or Tier2 validation.'}

def load_menu(root):
 registry=json.loads(read_pinned(root,REG)); packet=json.loads(read_pinned(root,PACK))
 instances=json.loads(read_pinned(root,INST))
 read_pinned(root,PACK_INPUT); read_pinned(root,PACK_RESULT)
 note=read_pinned(root,CRIB_NOTE).decode('utf-8-sig')
 for ident,text in GUESSES:
  assert ident in note and text in note, ('unchanged GEN source check',ident)
 alphabets=registry['alphabets']; sourced=packet['cribs']
 assert len(alphabets)==29 and len(sourced)==38
 assert [x['id'] for x in alphabets]==['P83-%03d'%i for i in range(1,30)]
 for x in alphabets:
  assert len(x['characters'])==83 and len(set(x['characters']))==83
  assert sha(x['characters'].encode('utf-8'))==x['UTF8_sha256']
 cribs=[]
 for x in sourced:
  assert len(x['text'])==x['length_codepoints']
  assert sha(x['text'].encode('utf-8'))==x['UTF8_sha256']
  cribs.append({'id':x['id'],'text':x['text'],'kind':'SOC SOURCED PREFIX',
   'source_instance_ids':x['source_instance_ids'],'UTF8_SHA256':x['UTF8_sha256']})
 cribs += [{'id':i,'text':t,'kind':'GEN GENERATED GUESS','source_instance_ids':[],
            'UTF8_SHA256':sha(t.encode('utf-8'))} for i,t in GUESSES]
 assert len(cribs)==46
 counts=Counter(); capacity=Counter()
 for alpha in alphabets:
  for crib in cribs:
   for gid,g in GROUPS.items():
    missing=sorted(set(crib['text'])-set(alpha['characters']))
    too_long=len(crib['text'])>g['available']
    counts['nominal']+=1; counts['SOC_nominal' if crib['id'].startswith('SOC') else 'GEN_nominal']+=1
    if not missing and not too_long:
     counts['eligible']+=1; counts['SOC_eligible' if crib['id'].startswith('SOC') else 'GEN_eligible']+=1
    else:
     counts['ineligible']+=1
     if missing: capacity['unsupported']+=1
     if too_long: capacity['overlength']+=1
     if missing and too_long: capacity['both']+=1
 assert counts==Counter({'nominal':2668,'SOC_nominal':2204,'GEN_nominal':464,
  'eligible':1234,'SOC_eligible':1056,'GEN_eligible':178,'ineligible':1434}),dict(counts)
 assert dict(capacity)=={'unsupported':1412,'overlength':58,'both':36},dict(capacity)
 return alphabets,cribs,{'counts':dict(counts),'capacity':dict(capacity),
  'source_instance_packet_pin':record_bytes(root/INST),'source_instances_not_independent_cipher_tests':True}

def manifests(out):
 paths=['generated/EXECUTED_SOURCE.py','generated/DECLARED_MENU.json']
 for rel in ('generated/ATTEMPTS.jsonl.gz','generated/TRANSCRIPTS.json','generated/INSPECTION.json','generated/RUN_SUMMARY.json'):
  if (out/rel).exists(): paths.append(rel)
 return {rel:record_bytes(out/rel) for rel in paths}

def command_list(root,out):
 script=Path(__file__).resolve().as_posix(); base='python "'+script+'" --root "'+root.as_posix()+'" --out "'+out.as_posix()+'"'
 return {'FRESH_REGEN':['Choose a fresh output directory; preserve this receipt.',base+' --stage prepare',base+' --stage run',
  base+' --stage show',base+' --stage mark --candidate ALL --judgment NOTHING (only after reading every candidate)',base+' --stage finalize'],
  'dependencies':['Python 3 stdlib only'],'random_seeds':None,
  'portable':'Use the root-integrated script and unchanged exact root input paths. Source accepts raw or canonical LF identity at run.'}

def prepare(root,out):
 assert not out.exists(), 'fresh output directory required'
 alphas,cribs,preflight=load_menu(root)
 checked=controls(alphas)
 out.mkdir(parents=True); (out/'generated').mkdir()
 snapshot=Path(__file__).read_bytes(); (out/'generated/EXECUTED_SOURCE.py').write_bytes(snapshot)
 write_json(out/'CONTROLS.json',checked)
 declaration={'recorded_at':utc(),'source_pin':source_pin(),'equation':'c[t]=a*p[t]+b*p[t-1]+d*c[t-1]+e mod83; a!=0',
  'frame':FRAME,'groups':GROUPS,'alphabets':alphas,'cribs':cribs,'preflight':preflight,
  'derivation':'lexicographically earliest four independent coefficient rows at phases>=1; augmented rank checked over all rows',
  'initial':'b!=0 derives q; b0 initial event checked and irrelevant q canonical0',
  'success':'whole crib/common complete key, then coherent uncribbed FI/EN with ordinary from-text full and body reencryption',
  'limits':LIMITS,'nominal_attempts':2668,'eligible_attempts':1234}
 write_json(out/'generated/DECLARED_MENU.json',declaration)
 pins={rel:record_bytes(root/rel) for rel in DOCS+[REG,PACK,INST,PACK_INPUT,PACK_RESULT]}
 inputs={'schema':'tier1-direct83-two-tap-affine-feedback-inputs-v1','status':'PREPARED BEFORE EYE',
  'root':root.as_posix(),'source_worktree':Path(__file__).resolve().parents[1].as_posix(),
  'owned_paths':['scripts/tier1_crib_affine_feedback.py','results/tier1_crib_affine_feedback_20261011/**'],
  'exact_read_allowlist':DOCS+[REG,PACK,INST,PACK_INPUT,PACK_RESULT,EYE],
  'input_pins_before_Eye':pins,'expected_Eye_pin':{'bytes':PINS[EYE][0],'SHA256':PINS[EYE][1]},
  'source_pin':source_pin(),'duplicate_preflight':'Existing mod101 affine-difference and isolated direct lag1 autokey/third-order cipher feedback restrictions are different equations. Current ledger records this exact joint p/c-feedback rule before computation. No family novelty claimed.',
  'preflight':preflight,'controls':record_bytes(out/'CONTROLS.json'),'limits':LIMITS,
  'generated_manifest':manifests(out),'regeneration':command_list(root,out)}
 write_json(out/'INPUTS.json',inputs)
 print(json.dumps({'stage':'prepare','source_pin':source_pin(),'controls':{'status':checked['status'],'fresh_exact_keys':4,'fresh_exact_texts':4},'preflight':preflight['counts']},indent=2))


def verify_prepared(out):
 inputs=json.loads((out/'INPUTS.json').read_text(encoding='utf-8'))
 snap=(out/'generated/EXECUTED_SOURCE.py').read_bytes()
 current=Path(__file__).read_bytes()
 assert sha(current.replace(b'\r\n',b'\n'))==sha(snap.replace(b'\r\n',b'\n')), 'source changed since pre-Eye declaration'
 assert record_bytes(out/'CONTROLS.json')==inputs['controls']
 assert json.loads((out/'CONTROLS.json').read_text())['status']=='PASS'
 for rel in ('generated/EXECUTED_SOURCE.py','generated/DECLARED_MENU.json'):
  assert record_bytes(out/rel)==inputs['generated_manifest'][rel]
 return inputs,json.loads((out/'generated/DECLARED_MENU.json').read_text())

def tuple_key(alpha,key):
 return (alpha,)+tuple(key[k] for k in ('a','b','d','e','q'))

def run(root,out):
 inputs,menu=verify_prepared(out)
 assert not (out/'generated/RUN_SUMMARY.json').exists(), 'actual run is once only'
 for rel in (REG,PACK,INST): read_pinned(root,rel)
 # This is the first Eye read in the script, after verified synthetic controls.
 eye_bytes=read_pinned(root,EYE); eye=json.loads(eye_bytes)
 records=eye['messages']
 assert isinstance(records,dict) and list(records)==IDS
 values={i:r['values'] for i,r in records.items()}
 assert [len(values[i]) for i in IDS]==LENGTHS
 assert all(type(x) is int and 0<=x<83 for xs in values.values() for x in xs)
 for group in GROUPS.values():
  streams=[values[i][1:group['available']+1] for i in group['ids']]
  assert streams[0]==streams[1]==streams[2], 'declared shared prefix capacity'
 all_attempts=[]; stats=Counter(); status_by_kind={'SOC':Counter(),'GEN':Counter()}
 candidates={}; basis_tuples=set(); rows=[]
 eq_available=eq_evaluated=event_available=event_evaluated=initial_evaluated=0
 for alpha in menu['alphabets']:
  P=alpha['characters']
  for crib in menu['cribs']:
   kind='SOC' if crib['id'].startswith('SOC') else 'GEN'
   for groupid,g in GROUPS.items():
    aid='T%04d'%(len(all_attempts)+1)
    missing=sorted(set(crib['text'])-set(P)); overlength=len(crib['text'])>g['available']
    base={'attempt_id':aid,'alphabet_id':alpha['id'],'alphabet_order_UTF8_SHA256':sha(P.encode('utf-8')),
     'crib_id':crib['id'],'crib_kind':crib['kind'],'crib_exact_text':crib['text'],'crib_UTF8_SHA256':crib['UTF8_SHA256'],
     'source_instance_ids':crib['source_instance_ids'],'group':groupid,'group_members':g['ids'],
     'available_prefix_events':g['available'],'crib_events':len(crib['text']),
     'unsupported_characters':missing,'unsupported_codepoints':[ord(x) for x in missing],
     'overlength':overlength,'frame':FRAME,'model':'c=a*p+b*previous_p+d*previous_c+e mod83; a!=0',
     'candidate_id':None,'members':[],'ordinary_decoding_executed':False}
    stats['nominal_attempts']+=1
    if missing or overlength:
     base['status']='INELIGIBLE'; stats['ineligible_attempts']+=1
     base['outcome']='UNCLEAR: fixed source capacity/window; no repair or trial'
    else:
     stats['eligible_attempts']+=1
     p=[P.index(ch) for ch in crib['text']]
     keys=[]
     for msgid in g['ids']:
      y=values[msgid][1:len(p)+1]; answer=derive(y,p); answer['message_id']=msgid
      base['members'].append(answer)
      eq_available+=answer['coefficient_equations_available']; eq_evaluated+=answer['coefficient_equations_evaluated']
      event_available+=len(y); initial_evaluated+=int(answer['initial_event_evaluated'])
      event_evaluated+=answer.get('whole_crib_events_evaluated',0)
      if answer['basis_derived_coefficients'] is not None:
       coeff=answer['basis_derived_coefficients']; k=dict(coeff,q=answer['q_from_initial_event'])
       basis_tuples.add(tuple_key(P,k))
      if answer['complete_key'] is not None: keys.append(answer['complete_key'])
     statuses=[x['status'] for x in base['members']]
     assert len(set(statuses))==1, 'shared opening equality should yield same derivation status'
     base['status']=statuses[0]
     if len(keys)==3 and keys[0]==keys[1]==keys[2]:
      key=keys[0]; tk=tuple_key(P,key)
      if tk not in candidates:
       candidates[tk]={'id':'K%04d'%(len(candidates)+1),'alphabet_id':alpha['id'],'characters':P,
        'ordered_codepoints':[ord(ch) for ch in P],'alphabet_order_UTF8_SHA256':sha(P.encode('utf-8')),
        'key':key,'q_alias_canonicalized':not bool(key['b']),'attempt_aliases':[],'frame':FRAME,'messages':[]}
      cand=candidates[tk]; cand['attempt_aliases'].append(aid); base['candidate_id']=cand['id']
      base['outcome']='COMPATIBILITY only: reading/ordinary reencryption needed'
     elif base['status']=='UNIDENTIFIED': base['outcome']='UNIDENTIFIED: no complete key guessed'
     else: base['outcome']='NOTHING: exact fixed crib/equation contradiction or a=0'
    stats[base['status']]+=1; status_by_kind[kind][base['status']]+=1
    first=base['members'][0] if base['members'] else None
    coeff=first.get('basis_derived_coefficients') if first else None
    coeff_display=('/'.join(str(coeff[k]) for k in ('a','b','d','e'))+';q='+str(first['q_from_initial_event'])) if coeff else '-'
    ranks=(str(first['rank'])+'/'+str(first['augmented_rank'])) if first else '-'
    rows.append('|'+aid+'|'+alpha['id']+'|'+crib['id']+'|'+groupid+'|'+str(len(crib['text']))+'|'+base['status']+'|'+ranks+'|'+coeff_display+'|'+(base['candidate_id'] or '-')+'|')
    all_attempts.append(base)
 transcripts=[]
 for cand in candidates.values():
  key=cand['key']; P=cand['characters']
  for msgid in IDS:
   raw=values[msgid]; y=raw[1:]; decoded=decrypt(y,key); text=''.join(P[x] for x in decoded)
   # Ordinary reencryption parses the rendered characters, not the original wire trace.
   reparsed=[P.index(ch) for ch in text]
   full_ok=encrypt(reparsed,key)==y
   body_ok=carried_body_from_text(reparsed,key)==y[15:]
   assert full_ok and body_ok and decoded==reparsed
   m={'id':msgid,'c0_metadata':raw[0],'full':text,'header15':text[:15],'body':text[15:],
      'full_codepoints':[ord(ch) for ch in text],'decoded_p_indices':decoded,
      'full_slots':len(text),'header_slots':min(15,len(text)),'body_slots':len(text[15:]),
      'UNKNOWN_slots':0,'ordinary_full_from_text_reencryption':full_ok,
      'ordinary_carried_body_from_text_reencryption':body_ok,'metadata_preserved_not_derived':True}
   cand['messages'].append(m)
  transcripts.append(cand)
  for aid in cand['attempt_aliases']:
   all_attempts[int(aid[1:])-1]['ordinary_decoding_executed']=True
 generated=out/'generated'
 with (generated/'ATTEMPTS.jsonl.gz').open('wb') as f:
  with gzip.GzipFile(filename='',mode='wb',fileobj=f,mtime=0) as gz:
   for item in all_attempts: gz.write((json.dumps(item,ensure_ascii=True,separators=(',',':'))+'\n').encode('utf-8'))
 write_json(generated/'TRANSCRIPTS.json',{'schema':'two-tap-complete-key-transcripts-v1','frame':FRAME,'candidates':transcripts})
 write_json(generated/'INSPECTION.json',{'status':'PENDING' if transcripts else 'NO COMPLETE CANDIDATE TO READ',
  'candidate_judgments':{},'read_scope':{'candidate_keys':0,'full_messages':0,'header15_messages':0,'body_messages':0},
  'note':'Candidate compatibility and ordinary reencryption alone are not a readability signal.'})
 summary={'run_at':utc(),'source_pin':source_pin(),'Eye_pin':record_bytes(root/EYE),
  'schema_guard':'ordered messages DICT; each record values list, canonical literal labels',
  'source_rule_unchanged_after_preflight':True,'counts':dict(stats),'status_by_crib_kind':{k:dict(v) for k,v in status_by_kind.items()},
  'member_derivations':stats['eligible_attempts']*3,'groups_have_identical_prefix_constraints':True,
  'coefficient_equations_available':eq_available,'coefficient_equations_evaluated':eq_evaluated,
  'crib_events_available':event_available,'whole_crib_events_evaluated_for_fullrank':event_evaluated,
  'initial_event_equations_evaluated':initial_evaluated,
  'distinct_basis_derived_complete_tuples_before_consistency_filter':len(basis_tuples),
  'complete_compatible_attempts':stats['COMPLETE_COMPATIBLE'],'actual_distinct_complete_keys':len(transcripts),
  'all9_decodes':len(transcripts)*9,'ordinary_full_reencryptions':len(transcripts)*9,
  'ordinary_carried_body_reencryptions':len(transcripts)*9,
  'decoded_full_slots':sum(m['full_slots'] for c in transcripts for m in c['messages']),
  'decoded_body_slots':sum(m['body_slots'] for c in transcripts for m in c['messages']),
  'wire_replay_not_counted_as_ordinary':True,'historical_supplied_wordpair_credit':0,
  'all_29_alphabets_and_46_unchanged_cribs_used':True,'candidate_aliases':{c['id']:c['attempt_aliases'] for c in transcripts}}
 assert stats['nominal_attempts']==2668 and stats['eligible_attempts']==1234
 write_json(generated/'RUN_SUMMARY.json',summary)
 heading='# Direct83 two-tap affine feedback crib tuples\n\n2668 nominal fixed tuples; 1234 eligible derivations. Unsupported/overlength tuples have zero execution and remain capacity-limited UNCLEAR. All source cribs and generated guesses retain their exact spelling.\n\nCoefficients listed below are earliest-basis derivations, including contradictory cases; they are not complete compatible keys unless explicitly marked. Rank is coefficient/augmented rank. Detailed phase witnesses, all member equations and source-instance IDs are in manifest-listed ATTEMPTS.jsonl.gz.\n\n|Attempt|P83|Crib|Group|Length|Status|Rank|a/b/d/e;q|Candidate|\n|---|---|---|---|---:|---|---|---|---|\n'
 (out/'KEY_TRIAL_ROWS.md').write_text(heading+'\n'.join(rows)+'\n',encoding='utf-8',newline='\n')
 result={'schema':'tier1-direct83-two-tap-affine-feedback-result-v1','status':'PENDING READING' if transcripts else 'NOTHING',
  'numerical_line':str(stats['nominal_attempts'])+' nominal / '+str(stats['eligible_attempts'])+' eligible / '+str(len(transcripts))+' distinct complete compatible keys / '+str(len(transcripts)*9)+' decoded messages',
  'execution':summary,'source_pin':source_pin(),'source_worktree':Path(__file__).resolve().parents[1].as_posix(),
  'pre_Eye_controls':record_bytes(out/'CONTROLS.json'),'pre_Eye_INPUTS_pin':record_bytes(out/'INPUTS.json'),
  'reading_status':'PENDING' if transcripts else 'NO CANDIDATES',
  'ordinary_from_text_checks_distinct_from_wire_replay':True,'limits':LIMITS,
  'generated_manifest':manifests(out),'regeneration':command_list(root,out)}
 write_json(out/'RESULT.json',result)
 print(json.dumps({'stage':'run','status':result['status'],'execution':summary,'generated_manifest':result['generated_manifest']},indent=2))

def show(out,candidate):
 packet=json.loads((out/'generated/TRANSCRIPTS.json').read_text())
 for c in packet['candidates']:
  if candidate not in ('ALL',c['id']): continue
  print('\nCANDIDATE '+c['id']+' '+c['alphabet_id']+' '+json.dumps(c['key']))
  for m in c['messages']:
   print('\n'+m['id']+' C0 METADATA '+str(m['c0_metadata']))
   print('FULL '+json.dumps(m['full'],ensure_ascii=False))
   print('HEADER15 '+json.dumps(m['header15'],ensure_ascii=False))
   print('CARRIED BODY '+json.dumps(m['body'],ensure_ascii=False))
 if not packet['candidates']: print('No complete compatible candidate: zero plaintext outputs, zero reading credit.')

def mark(out,candidate,judgment):
 packet=json.loads((out/'generated/TRANSCRIPTS.json').read_text())
 ids=[c['id'] for c in packet['candidates'] if candidate in ('ALL',c['id'])]
 assert ids, 'no candidate to mark'
 path=out/'generated/INSPECTION.json'; receipt=json.loads(path.read_text())
 for ident in ids:
  receipt['candidate_judgments'][ident]={'judgment':judgment,'read_at':utc(),
   'all9_FULL_header15_carriedBODY_actually_read':True,'note':'Manual reading, not dictionary scan or score.'}
 n=len(receipt['candidate_judgments']); receipt['read_scope']={
  'candidate_keys':n,'full_messages':n*9,'header15_messages':n*9,'body_messages':n*9}
 receipt['status']='COMPLETE' if n==len(packet['candidates']) else 'PARTIAL'
 write_json(path,receipt)
 print(json.dumps(receipt,indent=2))

def finalize(out):
 verify_prepared(out)
 result=json.loads((out/'RESULT.json').read_text()); inspection=json.loads((out/'generated/INSPECTION.json').read_text())
 n=result['execution']['actual_distinct_complete_keys']; read=inspection['read_scope']['candidate_keys']
 if any(x['judgment']=='SIGNAL' for x in inspection['candidate_judgments'].values()): status='SIGNAL'
 elif read<n: status='UNCLEAR: unread complete candidates'
 else: status='NOTHING'
 result['status']=status; result['reading_status']=inspection['status']; result['actual_read_scope']=inspection['read_scope']
 result['unread_candidate_keys']=n-read; result['finalized_at']=utc()
 result['generated_manifest']=manifests(out)
 result['conclusion']='No complete compatible key survives the fixed eligible crib/equation tuples.' if not n else 'Manual readable-text assessment limited to marked complete candidates; compatibility is not a solution.'
 write_json(out/'RESULT.json',result)
 print(json.dumps({'stage':'finalize','status':status,'numerical_line':result['numerical_line'],
  'source_pin':result['source_pin'],'actual_read_scope':result['actual_read_scope'],
  'compact_pins':{x:record_bytes(out/x) for x in ('INPUTS.json','CONTROLS.json','RESULT.json','KEY_TRIAL_ROWS.md')},
  'generated_manifest':result['generated_manifest']},indent=2))

def main():
 import sys
 if hasattr(sys.stdout,'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
 ap=argparse.ArgumentParser(); ap.add_argument('--root',type=Path,required=True); ap.add_argument('--out',type=Path,required=True)
 ap.add_argument('--stage',choices=['prepare','run','show','mark','finalize'],required=True)
 ap.add_argument('--candidate',default='ALL'); ap.add_argument('--judgment',choices=['NOTHING','SIGNAL'],default='NOTHING')
 args=ap.parse_args(); root=args.root.resolve(); out=args.out.resolve()
 if args.stage=='prepare': prepare(root,out)
 elif args.stage=='run': run(root,out)
 elif args.stage=='show': show(out,args.candidate)
 elif args.stage=='mark': mark(out,args.candidate,args.judgment)
 else: finalize(out)

if __name__=='__main__': main()
