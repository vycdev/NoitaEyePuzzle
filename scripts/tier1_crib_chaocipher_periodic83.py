#!/usr/bin/env python3
"""Fixed-book equal83 Chaocipher with crib-derived periodic read offsets."""
import argparse
from collections import Counter,defaultdict
from datetime import datetime,timezone
import gzip,hashlib,json
from pathlib import Path
WORD='LUMIKKI'; N=83; MID=41
REG='results/plaintext_alphabets_20261011/ALPHABETS.json'
SUP='results/tier1_base83_alphabet_bodies_20261011/ALPHABETS.json'
SOC='results/sourced_opening_cribs_20261011/COMPACT_PREFIXES.json'
KOC='results/kalevala_opening_cribs_20261011/COMPACT_PREFIXES.json'
CASE='results/sentence_case_opening_cribs_20261011/GUESSES.json'
GRM='results/grimm_opening_cribs_20261011/COMPACT_PREFIXES.json'
GRMR='results/grimm_opening_cribs_20261011/RESULT.json'
PRIMARY='results/chaocipher_rotation_source_20261011/CONTROL.json'
OLD='results/tier1_crib_chaocipher_rotation_20261011/RESULT.json'
OLDI='results/tier1_crib_chaocipher_rotation_20261011/INPUTS.json'
OLDS='scripts/tier1_crib_chaocipher_rotation.py'
C0='results/tier1_sourced_crib_chaocipher_c0_20261011/RESULT.json'
C0I='results/tier1_sourced_crib_chaocipher_c0_20261011/INPUTS.json'
C0S='scripts/tier1_sourced_crib_chaocipher_c0.py'
PLAN='notes/CRIB_ATTACK_PLAN.md';EYE='data/derived/messages.json'
DOCS=['AGENTS.md','notes/SOLVE_GOAL.md','notes/IDEAS.md','data/research-map.json',PLAN,'notes/DECRYPTION_ASSUMPTIONS.md','notes/PLAINTEXT_ALPHABETS.md','notes/SOURCED_OPENING_CRIBS.md']
PINS={REG:(78202,'1d3e180b00852c056a314abb6431c407e4e3c6ff82cda9723c124fa0538e80f0'),
 SUP:(3352,'ba593168eba45ac01b1f237abdf127a46142bd63d3d393ffa1416f83c382f027'),
 SOC:(266225,'ae204ee096a17b2f1dd6d189760c31eae837aacc689a95c27aa9c2d198692298'),
 KOC:(255952,'2f71b698ca92f38da6f5b78d8241a3a7b5331dce160fd9ee6fd23a994a70ab34'),
 CASE:(171810,'1258e6a528797aba9629163e95d14141d1c76363d71c966170efd85151804d10'),
 GRM:(970681,'fea09228e4d78db81b652f5981ddb9aa3403247b786fcf17d2dfbc4d11b66820'),
 GRMR:(9576,'47feabbdf0f2f3d0555901a69300423fa45bed4a92ea841efea7fa5263470ee1'),
 PRIMARY:(1472,'e506f2adf43877242f786feccbf23a594c4f49e924411b4617c5d61a112ee3b3'),
 OLD:(5701,'19c166c0f7e5e3f8629d1cbf7dc65f408292bdc234fa0d9825a40db21bb6bdb8'),
 OLDI:(8937,'76e0506261c4443a24f65c8c28fe434ef2253bd48b7d2217ea1a6f8be7a1d4ac'),
 OLDS:(24699,'43fef3d629ddb738a05541ce1439942a58b06df179afa14e99ba5ce25d4c9323'),
 C0:(12422,'242b7cad1d48c0ea64df454d95fd5240b8b8dc3de0fac2f26a75839e3326a35f'),
 C0I:(13476,'eee85a85987e3e9f8bd7d89ec866fb9200c4612e5f9600e13e54f8fbebe55fb4'),
 C0S:(41175,'4d5dd274245be5624b812b484a16ae9391bca479894839eaf18f643c1150ae5d'),
 EYE:(834847,'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08')}
GEN=[('G01','TERVETULOA MATKAAJA'),('G02','HYV\u00c4\u00c4 P\u00c4IV\u00c4\u00c4, ETSIJ\u00c4'),
 ('G03','NOIDAN SALAINEN VIESTI'),('G04','KOLMISILM\u00c4N SALAISUUS'),('G05','WELCOME TO THE WORLD'),
 ('G06','GREETINGS, TRAVELLER'),('G07','A MESSAGE FOR YOU'),('G08','THE SONG OF KALEVALA')]
GROUPS={'A':{'ids':['east1','west1','east2'],'capacity':24},'B':{'ids':['east4','west4','east5'],'capacity':20}}
IDS=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];LENGTHS=[99,103,118,102,137,124,119,120,114]
FRAME={'id':'C1-META-H15','c0':'opaque metadata ignored','c1':'plaintext event0',
 'header':'c1..c15,15 decoded slots','body':'c16,event15; both books and absolute key phase carry',
 'reset':'same two fixed initial books and complete K independently per original message','direction':'canonical forward','ending':'one literal character per label,no pad/drop'}
RULE='A=stableunique(LUMIKKI+P);L0=Pindices(A),R0=A;x=index_R(p);j=(x+K[t modL])mod83;emit left[j];left rotatej,pop1 insertfinal41;right rotatej+1,pop2 insertfinal41;BOTH usej,L1..10'
LIMITS=['Invented periodic-read83 adaptation of ordinary Chaocipher; midpoint41/word/P choice is not Noita authorship.',
 'Ciphertext alone fixes both book trajectories; fixed crib identifies complete periodic K,not a fitted right book.',
 'All30 fixed P,one literal LUMIKKI,all exact five-source texts; unsupported/overlength inputs never repaired.',
 'Only K all-zero is a global old initial-right-rotation alias,rho0; matching old GEN/frame negative may be reused,decoded-c0 SOC may not.',
 'Primitive aliases require exact whole-key repetition with divisor length; no cyclic key shifts or finite-prefix deduplication.',
 'A whole imposed crib fit is compatibility,not evidence of intended text; sustained coherent uncribbed FI/EN plus ordinary replay can supply SIGNAL.',
 'All83 positions ordinary; adjacent repeated ciphertext possible. No universal no-repeat/flatness/mod101/actual-isomorph explanation.',
 'Allnine previously exposed; no blind validation,unknown-book optimization,scorer,null,p-value,review,freeze,map or historical supplied-word credit.']

def sha(b):return hashlib.sha256(b).hexdigest()
def pin(p):
 b=p.read_bytes();return {'bytes':len(b),'raw_SHA256':sha(b)}
def source_pin():
 b=Path(__file__).read_bytes();lf=b.replace(b'\r\n',b'\n');return {'bytes':len(b),'raw_SHA256':sha(b),'canonical_LF_bytes':len(lf),'canonical_LF_SHA256':sha(lf)}
def write(p,x):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,ensure_ascii=True,indent=2)+'\n',encoding='utf-8',newline='\n')
def pinned(root,rel):
 b=(root/rel).read_bytes();assert (len(b),sha(b))==PINS[rel],('pin mismatch',rel);return b

def books(P):
 missing=sorted(set(WORD)-set(P))
 if missing:return None,missing
 A=''.join(dict.fromkeys(WORD+P));assert len(A)==len(set(A))==83
 return {'A':A,'left':[P.index(ch) for ch in A],'right':list(A)},[]

def update(left,right,j,mid=MID):
 n=len(left);assert len(right)==n and 0<=j<n
 l=left[j:]+left[:j];l.insert(mid,l.pop(1));k=(j+1)%n
 r=right[k:]+right[:k];r.insert(mid,r.pop(2));return l,r

def oracle_one(book,rotation,cut,mid):
 n=len(book);out=[None]*n
 for i in range(n):
  if i==cut:dest=mid
  else:
   removed_before=i-int(i>cut);dest=removed_before+int(removed_before>=mid)
  out[dest]=book[(i+rotation)%n]
 assert None not in out;return out

def oracle_update(left,right,j,mid):return oracle_one(left,j,1,mid),oracle_one(right,(j+1)%len(right),2,mid)

def encrypt(text,left,right,K,start=0,mid=MID,oracle=False):
 assert K and None not in K;left=list(left);right=list(right);output=[];indices=[]
 for t,ch in enumerate(text,start):
  x=next(i for i,y in enumerate(right) if y==ch);j=(x+K[t%len(K)])%len(left)
  output.append(left[j]);indices.append(j)
  left,right=(oracle_update if oracle else update)(left,right,j,mid)
 return output,left,right,indices

def trajectory(cipher,left,right,mid=MID):
 left=list(left);right=list(right);jvalues=[];rbooks=[]
 for c in cipher:
  j=left.index(c);jvalues.append(j);rbooks.append(''.join(right));left,right=update(left,right,j,mid)
 return {'j':jvalues,'right_before':rbooks,'terminal_left':left,'terminal_right':right}

def decrypt(cipher,left,right,K,start=0,mid=MID):
 trace=trajectory(cipher,left,right,mid);text=''.join(r[(j-K[t%len(K)])%len(r)] for t,j,r in zip(range(start,start+len(cipher)),trace['j'],trace['right_before']))
 return text,trace['terminal_left'],trace['terminal_right']

def primitive(K):
 for d in range(1,len(K)+1):
  if len(K)%d==0 and all(x==K[i%d] for i,x in enumerate(K)):return K[:d]
 raise AssertionError('missing primitive period')

def identify(text,tr,L):
 m=min(len(text),L);r=[(tr['j'][t]-tr['right_before'][t].index(text[t]))%83 for t in range(m)]
 return {'K':r+[None]*(L-m),'period':L,'identifying_residuals':r,'UNKNOWN_key_positions':list(range(m,L)),
  'status':'IDENTIFIED' if m==L else 'UNIDENTIFIED','primitive_K':primitive(r) if m==L else None}

def remaining(text,tr,key):
 L=key['period'];K=key['K'];res=[];bad=[]
 for t in range(L,len(text)):
  x=tr['right_before'][t].index(text[t]);observed=(tr['j'][t]-x)%83;expected=K[t%L];res.append(observed)
  if observed!=expected:bad.append({'phase':t,'cipher_index':t+1,'plaintext':text[t],'j':tr['j'][t],'right_plaintext_index':x,
   'observed_K_residual':observed,'expected_K':expected})
 return {'post_identification_residuals':res,'available':len(text)-L,'evaluated':len(text)-L,
  'matching_remaining':len(res)-len(bad),'status':'CONTRADICTION' if bad else 'CRIB_HIT','first_failure':bad[0] if bad else None}

def controls(primary,alphas):
 c=primary['control26'];left=list(c['left']);right=list(c['right'])
 wire,l,r,_=encrypt(c['plaintext'],left,right,[0],mid=13);assert ''.join(wire)==c['ciphertext']
 assert decrypt(wire,left,right,[0],mid=13)[0]==c['plaintext']
 for text,expected,el,er in [('W',c['ciphertext'][0],c['after_first_W_left'],c['after_first_W_right']),
  ('A',c['single_A_ciphertext'],c['after_single_A_left'],c['after_single_A_right'])]:
  one,l,r,_=encrypt(text,left,right,[0],mid=13);assert ''.join(one)==expected and ''.join(l)==el and ''.join(r)==er
 by={a['id']:a['characters'] for a in alphas};oracle_checks=0
 for n,mid in [(26,13),(83,41)]:
  l=list(range(n));r=[chr(0x100+i) for i in range(n)]
  for j in range(n):assert update(l,r,j,mid)==oracle_update(l,r,j,mid);oracle_checks+=1
 fixtures=[('P83-015',[82],'WELCOME TO THE WORLD. BOTH BOOKS KEEP MOVING.'),
  ('P83-016',[0,6,81],'HYV\u00c4\u00c4 P\u00c4IV\u00c4\u00c4, ETSIJ\u00c4. KIRJAIMET VAIHTAVAT PAIKKAA.'),
  ('P83-025',[4,0,82,17,3,9,27],'WELCOME TO THE WORLD. Count 0123456789, then read on.'),
  ('P83-011',[0,82,12,5,29,0,41,7,3,19],'HYV\u00c4\u00c4 P\u00c4IV\u00c4\u00c4, ETSIJ\u00c4. HELLO, TRAVELLER! FOLLOW THE WORDS.')]
 fresh=[];boundary=0
 for aid,K,text in fixtures:
  P=by[aid];B,missing=books(P);assert not missing and set(text)<=set(P) and primitive(K)==K
  c,l,r,j=encrypt(text,B['left'],B['right'],K);oracle=encrypt(text,B['left'],B['right'],K,oracle=True);assert (c,l,r,j)==oracle
  tr=trajectory(c,B['left'],B['right']);key=identify(text,tr,len(K));assert key['K']==K and remaining(text,tr,key)['status']=='CRIB_HIT'
  decoded,dl,dr=decrypt(c,B['left'],B['right'],K);assert decoded==text and (dl,dr)==(l,r)
  parsed=list(decoded);assert encrypt(parsed,B['left'],B['right'],K)[:3]==(c,l,r)
  _,hl,hr,_=encrypt(text[:15],B['left'],B['right'],K)
  cb,bl,br,_=encrypt(text[15:],hl,hr,K,start=15);assert cb==c[15:] and (bl,br)==(l,r)
  assert encrypt(text[15:],B['left'],B['right'],K)[0]!=c[15:]
  assert decrypt(c[15:],hl,hr,K,start=15)[0]==text[15:]
  for meta in (0,82):assert decrypt(([meta]+c)[1:],B['left'],B['right'],K)[0]==text
  assert all(encrypt(text,B['left'],B['right'],K)[0]==c for _ in range(9))
  bad=c[:];bad[len(K)+2]=(bad[len(K)+2]+1)%83;bt=trajectory(bad,B['left'],B['right']);bk=identify(text,bt,len(K));assert bk['K']==K and remaining(text,bt,bk)['status']=='CONTRADICTION'
  for n in sorted(set([0,1,len(K)-1,len(K),len(K)+1,14,15,16,82,83,84,2*len(K)-1,2*len(K)+1])):
   sample=''.join(P[(11+7*t)%83] for t in range(n));w,ll,rr,_=encrypt(sample,B['left'],B['right'],K)
   assert decrypt(w,B['left'],B['right'],K)[0]==sample and encrypt(sample,B['left'],B['right'],K,oracle=True)[:3]==(w,ll,rr)
   h=min(15,n);_,a,b,_=encrypt(sample[:h],B['left'],B['right'],K);assert encrypt(sample[h:],a,b,K,start=h)[0]==w[h:];boundary+=1
  fresh.append({'alphabet':aid,'K':K,'primitive_period':len(K),'plaintext':text,'exact_complete_key':True,'exact_fulltext':True,'ordinary_full_and_carried_body_reencryption':True,'corruption_rejected':True})
 P=by['P83-015'];B=books(P)[0];x=B['right'].index('W');j=(x+82)%83
 actual=update(B['left'],B['right'],j);assert actual[1]==oracle_one(B['right'],j+1,2,41) and actual[1]!=oracle_one(B['right'],x+1,2,41)
 for j in range(83):
  text=B['right'][(j-82)%83];c,_,_,_=encrypt(text,B['left'],B['right'],[82]);assert c==[B['left'][j]]
 assert primitive([1,2,1,2])==[1,2] and primitive([1,2,1])==[1,2,1] and primitive([0]*10)==[0] and primitive([2,1])!=primitive([1,2])
 short='HELLO';wire=encrypt(short,B['left'],B['right'],[1,2,3,4,5,6,7])[0];unknown=identify(short,trajectory(wire,B['left'],B['right']),7)
 assert unknown['status']=='UNIDENTIFIED' and unknown['UNKNOWN_key_positions']==[5,6] and None in unknown['K']
 assert encrypt('',B['left'],B['right'],[82])[:3]==([],B['left'],B['right'])
 # Explicit repeated-label counterexample: choose read j0 at each event.
 K=[82];first=B['right'][1];_,l,r,_=encrypt(first,B['left'],B['right'],K);second=r[1]
 repeats=encrypt(first+second,B['left'],B['right'],K)[0];assert repeats==[B['left'][0]]*2
 return {'status':'PASS','published26_K0_vector_and_W_A_updates':True,'primary_source':primary['source'],'independent_update_oracles':oracle_checks,
  'four_fresh_exact_primitive_K_fulltexts':fresh,'boundary_checks':boundary,'right_update_uses_j_not_x':True,'all83_initial_read_indices':True,
  'exact_divisor_repetition_not_cyclic_shift_or_prefix':True,'short_keys_UNKNOWN_not_guessed':unknown,
  'reset_metadata_headercarry_checks':True,'repeated_labels_counterexample':{'plaintext':first+second,'cipher':repeats},
  'before_Eye':True,'limits':'Implementation controls,not blind unknown-book fitting or Tier2 review.'}

def load_menu(root):
 raw={rel:pinned(root,rel) for rel in PINS if rel!=EYE}; data={rel:json.loads(b) for rel,b in raw.items() if rel not in [OLDS,C0S]}
 alphas=data[REG]['alphabets']+data[SUP]['alphabets'];assert len(alphas)==30
 assert [a['id'] for a in alphas]==['P83-%03d'%i for i in range(1,31)]
 for a in alphas:assert len(a['characters'])==len(set(a['characters']))==83 and sha(a['characters'].encode())==a['UTF8_sha256']
 plan=(root/PLAN).read_text(encoding='utf-8-sig');assert all(text in plan for _,text in GEN)
 nominal=[]
 def append(source,x,group):
  nominal.append({'source':source,'source_id':x['id'],'group':group,'text':x['text'],'source_instance_ids':x.get('source_instance_ids',[])})
 for x in data[SOC]['cribs']:
  for g in GROUPS:append('SOC',x,g)
 for ident,text in GEN:
  for g in GROUPS:append('GEN',{'id':ident,'text':text},g)
 for x in data[KOC]['cribs']:append('KOC',x,x['group_name'])
 assert len(data[CASE]['guesses'])==16
 for x in data[CASE]['guesses']:
  for g in GROUPS:append('CASE',x,g)
 for x in data[GRM]['cribs']:append('GRM',x,x['group_name'])
 assert len(nominal)==598
 merged={}
 for x in nominal:
  key=(x['group'],x['text']);origin={k:v for k,v in x.items() if k not in ['group','text']}
  if key not in merged:merged[key]={'id':'CCP%03d'%(len(merged)+1),'group':x['group'],'text':x['text'],'length':len(x['text']),
   'UTF8_SHA256':sha(x['text'].encode()),'origins':[]}
  merged[key]['origins'].append(origin)
 windows=list(merged.values());configs=[];capacity=Counter()
 for a in alphas:
  B,missing=books(a['characters']);configs.append({'alphabet':a['id'],'book':B,'unsupported_word':missing})
  for w in windows:
   bad=not set(w['text'])<=set(a['characters']);over=w['length']>GROUPS[w['group']]['capacity']
   capacity['nominal_attempts']+=10;capacity['unsupported_word_flag']+=10*bool(missing);capacity['unsupported_crib_flag']+=10*bad;capacity['overlength_flag']+=10*over
   capacity['CAPACITY_SKIP' if missing or bad or over else 'raw_eligible_tuples']+=10
 old=data[OLD];oldi=data[OLDI]
 assert old['whole_group_crib_hits']==0 and old['eligible_attempts']==178 and old['literal_keywords']==1
 assert oldi['word']==WORD and oldi['midpoint']==41 and 'c0 ignored metadata' in oldi['framing']
 assert old['Eye_input']['sha256']==PINS[EYE][1] and old['Eye_input']['bytes']==PINS[EYE][0]
 assert oldi['input_manifest'][REG]['sha256']==PINS[REG][1] and 'A=stableunique(LUMIKKI+exact orderedP)' in old['fixed_rule']
 assert 'c0 is decoded event0' in raw[C0S].decode('utf-8-sig')
 prior={'old_c1_GEN':{'result':OLD,'pin':pin(root/OLD),'book':'fixed LUMIKKI;initial rho0 matches only all-zero K',
  'supported_orders':29,'group_capacities':[24,20],'GEN':GEN,'eligible_group_checks':178,'whole_group_hits':0,'frame':FRAME},
  'decoded_c0_SOC':{'result':C0,'pin':pin(root/C0),'same_read_rule_K0_but_different_frame':True,'reuse':False,
  'reason':'Processes c0 as text/state before imposing SOC at c1; current c0 metadata never advances books.'},
  'matching_c1_SOC_negative':'No exact matching c1-start SOC negative found in current ledger or named prior sources; all these are new checks.',
  'global_rotation_alias':'Only all-zero K/rho0; nonzero constant K is not a global initial-right-rotation alias because update splice is nonaffine.',
  'within_menu':'Exact complete periodic key repetition with divisor length; smaller same-P/book/crib/frame result may be reused after identification,never cyclicshift or prefix coincidence.'}
 return {'schema':'declared_chaocipher_periodic83_v1','rule':RULE,'frame':FRAME,'limits':LIMITS,'word':WORD,'periods':list(range(1,11)),
  'alphabets':alphas,'configs':configs,'windows':windows,'source_group_inputs':len(nominal),'exact_group_text_dedup_aliases':len(nominal)-len(windows),
  'sources':dict(Counter(x['source'] for x in nominal)),'preflight':dict(capacity),'prior':prior,'primary':data[PRIMARY]}

def manifest(out):
 names=['DECLARED_MENU.json','EXECUTED_SOURCE.py','ATTEMPTS.jsonl.gz','RUN_SUMMARY.json','CANDIDATE_KEYS.json','TRANSCRIPTS.json','INSPECTION.json']
 return {n:pin(out/'generated'/n) for n in names if (out/'generated'/n).is_file()}

def commands():
 base='python -X utf8 scripts/tier1_crib_chaocipher_periodic83.py --root . --out results/FRESH_CRIB_CHAOCIPHER_PERIODIC83_20261011'
 return {'fresh_prepare':base+' --stage prepare','run_once':base+' --stage run','read_if_candidates_exist':base+' --stage show',
  'mark_only_after_actual_full_reading':base+' --stage mark --assessment "NO sustained uncribbed FI/EN"','finalize':base+' --stage finalize',
  'dependencies':'Python3 standard library only; exact named input/source pins; no network,PRNG,old-module execution or external code',
  'out_must_be_fresh':True,'zero_candidates':'No show/mark needed and no read credit allowed.'}

def prepare(root,out):
 assert not out.exists(),'fresh output required';source_before=source_pin();menu=load_menu(root);cc=controls(menu['primary'],menu['alphabets']);assert source_pin()==source_before
 out.mkdir(parents=True);g=out/'generated';g.mkdir();write(g/'DECLARED_MENU.json',menu);(g/'EXECUTED_SOURCE.py').write_bytes(Path(__file__).read_bytes());write(out/'CONTROLS.json',cc)
 inp={'schema':'chaocipher_periodic83_inputs_v1','prepared_UTC':datetime.now(timezone.utc).isoformat(),'owned_paths':['scripts/tier1_crib_chaocipher_periodic83.py','results/'+out.name+'/**'],
  'read_allowlist':list(dict.fromkeys(DOCS+list(PINS))),'input_pins':{rel:{'bytes':v[0],'raw_SHA256':v[1]} for rel,v in PINS.items()},
  'instruction_pins':{rel:pin(root/rel) for rel in DOCS},'source_before_controls':source_before,'source_after_controls':source_pin(),
  'canonical_LF_compatibility':'Exact raw or canonical-LF semantic-equivalent line endings accepted; no BOM stripping in byte pins.',
  'fixed_rule':RULE,'frame':FRAME,'limits':LIMITS,'menu_preflight':menu['preflight'],'source_group_inputs':menu['source_group_inputs'],
  'dedup_group_text_hypotheses':len(menu['windows']),'origin_aliases':menu['exact_group_text_dedup_aliases'],'source_counts':menu['sources'],
  'prior_alias_scope':menu['prior'],'primary_source':menu['primary']['source'],'controls_pin':pin(out/'CONTROLS.json'),
  'source_access':'All prior own project sources read as data only; no old CLI/functions/imports executed.',
  'generated_manifest':manifest(out),'regeneration':commands()}
 write(out/'INPUTS.json',inp);print(json.dumps({'stage':'prepare','controls':'PASS','source':source_before,'preflight':menu['preflight'],
  'source_group_inputs':menu['source_group_inputs'],'dedup_windows':len(menu['windows']),'origin_aliases':menu['exact_group_text_dedup_aliases'],'Eye_access':0}))

def guard(out):
 inp=json.loads((out/'INPUTS.json').read_bytes());assert source_pin()['canonical_LF_SHA256']==inp['source_before_controls']['canonical_LF_SHA256'],'source changed after preparation'
 assert pin(out/'CONTROLS.json')==inp['controls_pin'] and json.loads((out/'CONTROLS.json').read_bytes())['status']=='PASS'
 for n,p in inp['generated_manifest'].items():assert pin(out/'generated'/n)==p,('prepared artifact changed',n)
 return inp

def render(cid,a,conf,K,messages,origins):
 B=conf['book'];rows=[]
 for mid,record in messages:
  observed=record['values'];c=observed[1:];full,l,r=decrypt(c,B['left'],B['right'],K)
  ordinary,ll,rr,_=encrypt(list(full),B['left'],B['right'],K);assert ordinary==c and (ll,rr)==(l,r)
  header=full[:15];body=full[15:];_,hl,hr,_=encrypt(list(header),B['left'],B['right'],K)
  bw,bl,br,_=encrypt(list(body),hl,hr,K,start=len(header));assert bw==c[15:] and (bl,br)==(l,r)
  # Numerical replay alone is separately reported; ordinary checks above parse literal characters.
  wire,lw,rw,_=encrypt(full,B['left'],B['right'],K);assert wire==c and (lw,rw)==(l,r)
  rows.append({'message':mid,'c0_metadata':observed[0],'FULL':full,'header15':header,'BODY_c16':body,'full_slots':len(full),'header_slots':len(header),'body_slots':len(body),
   'UNKNOWN_positions':[],'ordinary_from_text_full_reencryption':True,'ordinary_from_text_carried_body_reencryption':True,'numeric_wire_replay':True})
 return {'candidate_id':cid,'alphabet':a['id'],'P':a['characters'],'WORD':WORD,'initial_left':B['left'],'initial_right':''.join(B['right']),
  'primitive_K':K,'period':len(K),'midpoint':41,'frame':FRAME,'origins':origins,'messages':rows}
def run(root,out):
 inp=guard(out);g=out/'generated';assert not (g/'RUN_SUMMARY.json').exists(),'actual run already recorded'
 for rel in PINS:
  if rel!=EYE:pinned(root,rel)
 menu=json.loads((g/'DECLARED_MENU.json').read_bytes());alph={a['id']:a for a in menu['alphabets']}
 data=json.loads(pinned(root,EYE));assert isinstance(data['messages'],dict)
 messages=list(data['messages'].items());assert [m for m,_ in messages]==IDS and [len(x['values']) for _,x in messages]==LENGTHS
 assert all(isinstance(v,int) and 0<=v<83 for _,x in messages for v in x['values']);bymsg=dict(messages)
 for group in GROUPS.values():assert len({tuple(bymsg[mid]['values'][1:1+group['capacity']]) for mid in group['ids']})==1
 zeros=['nominal_attempts','CAPACITY_SKIP','raw_eligible_tuples','identified_tuples','UNIDENTIFIED','new_equation_checked_tuples','CONTRADICTION','CRIB_HIT',
  'PRIOR_PRECLUDED_K0','WITHIN_PERIOD_ALIAS_PRECLUDED','WITHIN_PERIOD_ALIAS_HIT','member_key_derivations','identifying_slots_evaluated',
  'whole_crib_coordinates_available','post_checks_available','post_checks_evaluated','post_checks_skipped_old_exact_alias','post_checks_skipped_within_period_alias']
 counts=Counter({k:0 for k in zeros});byalpha=defaultdict(Counter);bysource=defaultdict(Counter);byperiod=defaultdict(Counter);table=defaultdict(Counter)
 candidates={};proposed=set();tuple_number=0;prefix_trajectory_steps=0
 def add(aid,w,L,name,n=1):
  counts[name]+=n;byalpha[aid][name]+=n;byperiod[L][name]+=n
  # Origins stay distinct; a cross-source text alias is attributed to all source labels,not summed as unique work.
  sources=sorted({x['source'] for x in w['origins']})
  for src in sources:bysource[src][name]+=n;table[(aid,src,L)][name]+=n
 def signature(B,K):return (tuple(B['left']),''.join(B['right']),tuple(K),MID,FRAME['id'])
 def queue(a,conf,key,w,L,attempt_id):
  prim=key['primitive_K'];sig=signature(conf['book'],prim);origin={'attempt_id':attempt_id,'alphabet':a['id'],'window':w['id'],'group':w['group'],'nominal_period':L,'source_origins':w['origins']}
  if sig in candidates:candidates[sig]['origins'].append(origin)
  else:candidates[sig]={'a':a,'conf':conf,'K':prim,'origins':[origin]}
 with (g/'ATTEMPTS.jsonl.gz').open('wb') as rawstream,gzip.GzipFile(filename='',mode='wb',fileobj=rawstream,mtime=0) as stream:
  for conf in menu['configs']:
   aid=conf['alphabet'];a=alph[aid];P=a['characters'];B=conf['book'];trajectories={}
   if B:
    for group,setting in GROUPS.items():
     trajectories[group]={mid:trajectory(bymsg[mid]['values'][1:1+setting['capacity']],B['left'],B['right']) for mid in setting['ids']}
     prefix_trajectory_steps+=3*setting['capacity']
   for w in menu['windows']:
    missing=sorted(set(w['text'])-set(P));over=w['length']>GROUPS[w['group']]['capacity'];seen={}
    for L in menu['periods']:
     tuple_number+=1;tid='CCPT%06d'%tuple_number;add(aid,w,L,'nominal_attempts')
     row={'attempt_id':tid,'assumptions_reference':'generated/DECLARED_MENU.json','rule':RULE,'alphabet':aid,'P':P,'word':WORD,
      'window':w['id'],'text_UTF8_SHA256':w['UTF8_SHA256'],'group':w['group'],'group_members':GROUPS[w['group']]['ids'],
      'source_origins':w['origins'],'frame':FRAME,'nominal_period':L,'midpoint':41,
      'initial_left':B['left'] if B else None,'initial_right':''.join(B['right']) if B else None}
     if conf['unsupported_word'] or missing or over:
      row.update(status='CAPACITY_SKIP',unsupported_word=conf['unsupported_word'],unsupported_crib=missing,overlength=over,
       identifying_slots_evaluated=0,post_checks_evaluated=0,new_equation_checked=0);add(aid,w,L,'CAPACITY_SKIP')
     else:
      add(aid,w,L,'raw_eligible_tuples');mids=GROUPS[w['group']]['ids'];trs=[trajectories[w['group']][mid] for mid in mids]
      keys=[identify(w['text'],tr,L) for tr in trs];key=keys[0];assert all(k==key for k in keys)
      ident=3*min(L,w['length']);available=3*max(0,w['length']-L)
      add(aid,w,L,'member_key_derivations',3);add(aid,w,L,'identifying_slots_evaluated',ident)
      add(aid,w,L,'whole_crib_coordinates_available',3*w['length']);add(aid,w,L,'post_checks_available',available)
      row.update(actual_key=key,identifying_slots_evaluated=ident,post_checks_available=available)
      if key['status']=='UNIDENTIFIED':
       row.update(status='UNIDENTIFIED',post_checks_evaluated=0,new_equation_checked=0);add(aid,w,L,'UNIDENTIFIED')
      else:
       add(aid,w,L,'identified_tuples');prim=key['primitive_K'];d=len(prim);proposed.add(signature(B,prim))
       old_refs=[x for x in w['origins'] if x['source']=='GEN' and (x['source_id'],w['text']) in GEN]
       if prim==[0] and old_refs and aid!='P83-030':
        row.update(status='PRIOR_PRECLUDED_K0',post_checks_evaluated=0,new_equation_checked=0,
         prior_exact_negative={'result':OLD,'pin':inp['input_pins'][OLD],'alphabet':aid,'word':WORD,'rho':0,'K':[0],
          'GEN_origin_refs':old_refs,'group':w['group'],'position':'c1','frame':FRAME},
         reason='Whole-model all-zero K exactly equals prior rho0 with identical books/P/GEN/window/frame; no new remaining equations.')
        add(aid,w,L,'PRIOR_PRECLUDED_K0');add(aid,w,L,'post_checks_skipped_old_exact_alias',available)
       elif d<L:
        earlier=seen[d];assert earlier['primitive_K']==prim
        negative=earlier['status'] in ['CONTRADICTION','PRIOR_PRECLUDED_K0','WITHIN_PERIOD_ALIAS_PRECLUDED']
        status='WITHIN_PERIOD_ALIAS_PRECLUDED' if negative else 'WITHIN_PERIOD_ALIAS_HIT'
        row.update(status=status,post_checks_evaluated=0,new_equation_checked=0,
         exact_primitive_alias={'representative_attempt':earlier['attempt_id'],'primitive_K':prim,'primitive_period':d,'same_window_and_books':True},
         reason='Complete L-entry mask repeats divisor d; same infinite phase0 sequence,not a prefix/cyclicshift alias.')
        add(aid,w,L,status);add(aid,w,L,'post_checks_skipped_within_period_alias',available)
        if not negative:queue(a,conf,key,w,L,tid)
       else:
        add(aid,w,L,'new_equation_checked_tuples');checks=[remaining(w['text'],tr,key) for tr in trs]
        evaluated=sum(x['evaluated'] for x in checks);assert evaluated==available;add(aid,w,L,'post_checks_evaluated',evaluated)
        status='CRIB_HIT' if all(x['status']=='CRIB_HIT' for x in checks) else 'CONTRADICTION'
        row.update(status=status,post_checks_evaluated=evaluated,new_equation_checked=1,member_checks=dict(zip(mids,checks)))
        add(aid,w,L,status)
        if status=='CRIB_HIT':queue(a,conf,key,w,L,tid)
       seen[L]={'attempt_id':tid,'status':row['status'],'primitive_K':prim}
     stream.write((json.dumps(row,ensure_ascii=True,separators=(',',':'))+'\n').encode())
 readings=[]
 for i,candidate in enumerate(candidates.values(),1):readings.append(render('CCPK%04d'%i,candidate['a'],candidate['conf'],candidate['K'],messages,candidate['origins']))
 counts.update({'distinct_proposed_complete_semantic_keys_before_filter':len(proposed),'distinct_surviving_complete_keys':len(readings),
  'all9_candidate_sets':len(readings),'full_candidate_decodes':9*len(readings),'ordinary_from_text_full_checks':9*len(readings),
  'ordinary_from_text_carried_body_checks':9*len(readings),'numeric_wire_replays':9*len(readings),'decoded_full_slots':1027*len(readings),
  'decoded_header_slots':135*len(readings),'decoded_body_slots':892*len(readings),'historical_supplied_word_credit':0,
  'literal_keywords':1,'ciphertext_only_prefix_trajectory_steps':prefix_trajectory_steps})
 assert counts['nominal_attempts']==menu['preflight']['nominal_attempts'] and counts['CAPACITY_SKIP']==menu['preflight']['CAPACITY_SKIP']
 assert counts['raw_eligible_tuples']==menu['preflight']['raw_eligible_tuples']
 assert counts['raw_eligible_tuples']==sum(counts[x] for x in ['new_equation_checked_tuples','PRIOR_PRECLUDED_K0','WITHIN_PERIOD_ALIAS_PRECLUDED','WITHIN_PERIOD_ALIAS_HIT','UNIDENTIFIED'])
 assert counts['new_equation_checked_tuples']==counts['CONTRADICTION']+counts['CRIB_HIT']
 assert counts['post_checks_available']==counts['post_checks_evaluated']+counts['post_checks_skipped_old_exact_alias']+counts['post_checks_skipped_within_period_alias']
 summary={'schema':'chaocipher_periodic83_execution_v1','executed_UTC':datetime.now(timezone.utc).isoformat(),'counts':dict(counts),
  'by_alphabet':{k:dict(v) for k,v in byalpha.items()},'by_source':{k:dict(v) for k,v in bysource.items()},'by_period':{k:dict(v) for k,v in byperiod.items()},
  'source_attribution':'Cross-source aliases retain all origins; by_source is nonexclusive if a literal/group repeats across sources.',
  'table':[{'alphabet':k[0],'source':k[1],'period':k[2],'counts':dict(v)} for k,v in table.items()],
  'Eye_pin':{'path':EYE,**pin(root/EYE)},'source_execution_pin':source_pin(),
  'trajectory':'Canonical values only; c0 omitted before any book update; trajectories depend only on ciphertext and fixed initial books,not crib/key.',
  'actual_work':'Every eligible firstL residue is computed; old zero-key and exact primitive aliases skip remaining lookup checks and add0 new checked tuples.'}
 write(g/'RUN_SUMMARY.json',summary)
 write(g/'CANDIDATE_KEYS.json',{'keys':[{k:v for k,v in c.items() if k!='messages'} for c in readings]})
 write(g/'TRANSCRIPTS.json',{'frame':FRAME,'candidates':readings})
 write(g/'INSPECTION.json',{'status':'PENDING' if readings else 'NO_CANDIDATES','candidate_ids_read':[],
  'full_outputs_read':0,'header_outputs_read':0,'body_outputs_read':0,'coherent_uncribbed_passages':0,'assessment':None})
 print(json.dumps({'stage':'run','counts':dict(counts),'candidate_ids':[x['candidate_id'] for x in readings]}))

def show(out):
 packet=json.loads((out/'generated/TRANSCRIPTS.json').read_bytes())
 for c in packet['candidates']:
  print('CANDIDATE '+c['candidate_id']+' '+c['alphabet']+' K='+str(c['primitive_K']))
  for x in c['messages']:print(json.dumps({'message':x['message'],'c0_metadata':x['c0_metadata'],'FULL':x['FULL'],'HEADER15':x['header15'],'BODY_c16':x['BODY_c16']},ensure_ascii=False))
 print('END all complete candidate displays')

def mark(out,assessment):
 assert assessment,'literal actual-reader assessment required'
 cs=json.loads((out/'generated/TRANSCRIPTS.json').read_bytes())['candidates'];assert cs,'Zero candidates cannot receive reading credit'
 write(out/'generated/INSPECTION.json',{'status':'READ','candidate_ids_read':[c['candidate_id'] for c in cs],
  'full_outputs_read':9*len(cs),'header_outputs_read':9*len(cs),'body_outputs_read':9*len(cs),'full_slots_read':1027*len(cs),'body_slots_read':892*len(cs),
  'coherent_uncribbed_passages':0,'assessment':assessment,'reader':'Actual full UTF8 strings reached reader context','read_UTC':datetime.now(timezone.utc).isoformat()})

def finalize(out):
 inp=json.loads((out/'INPUTS.json').read_bytes());summary=json.loads((out/'generated/RUN_SUMMARY.json').read_bytes());cc=summary['counts']
 assert source_pin()['canonical_LF_SHA256']==inp['source_before_controls']['canonical_LF_SHA256']
 reading=json.loads((out/'generated/INSPECTION.json').read_bytes());status='UNCLEAR_UNREAD' if cc['distinct_surviving_complete_keys'] and reading['status']!='READ' else 'NOTHING'
 result={'schema':'chaocipher_periodic83_result_v1','status':status,'rule':RULE,'frame':FRAME,'limits':LIMITS,
  'counts':cc,'by_source':summary['by_source'],'by_period':summary['by_period'],'by_alphabet':summary['by_alphabet'],
  'source_group_inputs':inp['source_group_inputs'],'exact_group_text_hypotheses':inp['dedup_group_text_hypotheses'],'source_origin_aliases':inp['origin_aliases'],
  'capacity':'Unsupported word/crib and overlength flags overlap; their union is CAPACITY_SKIP,not a cipher contradiction.',
  'prior_alias_scope':inp['prior_alias_scope'],'primary_source':inp['primary_source'],'controls_pin':inp['controls_pin'],
  'inspection':reading,'assessment':'No coherent uncribbed FI/EN in actually read outputs.' if reading['status']=='READ' else 'Zero complete hits;no plaintext output existed to inspect and0 reading credit.',
  'source_prepared':inp['source_before_controls'],'source_executed':summary['source_execution_pin'],'source_final':source_pin(),
  'generated_manifest':manifest(out),'regeneration':commands(),'original_receipts_preserved':True}
 write(out/'RESULT.json',result)
 lines=['# Fixed periodic-read83 Chaocipher crib rows','',
  'One LUMIKKI book pair per fixed alphabet; all origins retained. Nominal/capacity metadata,first-key identification,prior/primitive alias reuse and new remaining-equation checks are distinct. No historical supplied-word credit. Complete tuples/K/books/witnesses are in generated/ATTEMPTS.jsonl.gz.','',
  '| Alphabet | Source | L | Nominal | Capacity | Identified | Old K0 | Primitive negative alias | New checks | Contradictions | Hits |',
  '|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
 for r in summary['table']:
  x=r['counts'];v=[x.get(k,0) for k in ['nominal_attempts','CAPACITY_SKIP','identified_tuples','PRIOR_PRECLUDED_K0','WITHIN_PERIOD_ALIAS_PRECLUDED','new_equation_checked_tuples','CONTRADICTION','CRIB_HIT']]
  lines.append('| '+r['alphabet']+' | '+r['source']+' | '+str(r['period'])+' | '+' | '.join(map(str,v))+' |')
 (out/'KEY_TRIAL_ROWS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')
 assert all((out/n).stat().st_size<1048576 for n in ['INPUTS.json','CONTROLS.json','RESULT.json','KEY_TRIAL_ROWS.md'])
 print(json.dumps({'stage':'finalize','status':status,'counts':cc,'source':source_pin(),
  'compact_pins':{n:pin(out/n) for n in ['INPUTS.json','CONTROLS.json','RESULT.json','KEY_TRIAL_ROWS.md']},'generated_manifest':result['generated_manifest']}))

def main():
 import sys
 if hasattr(sys.stdout,'reconfigure'):sys.stdout.reconfigure(encoding='utf-8')
 ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,default=Path('.'));ap.add_argument('--out',type=Path,required=True)
 ap.add_argument('--stage',choices=['prepare','run','show','mark','finalize'],required=True);ap.add_argument('--assessment',default='')
 x=ap.parse_args();root=x.root.resolve();out=x.out.resolve()
 if x.stage=='prepare':prepare(root,out)
 elif x.stage=='run':run(root,out)
 elif x.stage=='show':show(out)
 elif x.stage=='mark':mark(out,x.assessment)
 else:finalize(out)
if __name__=='__main__':main()