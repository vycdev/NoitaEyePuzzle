#!/usr/bin/env python3
"""Fixed L5 progressive Quagmire83 crib screen. Own stdlib implementation.
Known source books; no fitted permutations/scorer/null or old-module execution.
"""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import gzip
import hashlib
import json
from pathlib import Path

M=83; L=5
REG='results/plaintext_alphabets_20261011/ALPHABETS.json'
SUP='results/tier1_base83_alphabet_bodies_20261011/ALPHABETS.json'
SOC='results/sourced_opening_cribs_20261011/COMPACT_PREFIXES.json'
KOC='results/kalevala_opening_cribs_20261011/COMPACT_PREFIXES.json'
PLAN='notes/CRIB_ATTACK_PLAN.md'; EYE='data/derived/messages.json'
OLDQ='results/tier1_crib_quagmire83_20261011/RESULT.json'
OLDQI='results/tier1_crib_quagmire83_20261011/INPUTS.json'
OLDQS='scripts/tier1_crib_quagmire83.py'
OLDG='results/tier1_crib_gromark83_20261011/RESULT.json'
OLDGI='results/tier1_crib_gromark83_20261011/INPUTS.json'
OLDGS='scripts/tier1_crib_gromark83.py'
PINS={REG:(78202,'1d3e180b00852c056a314abb6431c407e4e3c6ff82cda9723c124fa0538e80f0'),
 SUP:(3352,'ba593168eba45ac01b1f237abdf127a46142bd63d3d393ffa1416f83c382f027'),
 SOC:(266225,'ae204ee096a17b2f1dd6d189760c31eae837aacc689a95c27aa9c2d198692298'),
 KOC:(255952,'2f71b698ca92f38da6f5b78d8241a3a7b5331dce160fd9ee6fd23a994a70ab34'),
 PLAN:(10325,'44640c0844836cf0d047e06628f1d9832f358aa996d19c18abcf90bb88390f3f'),
 OLDQ:(17002,'ae31ddf3f82935f430efdabd64f65dfe0a9d9504e0d4b219ba0293b6c7bd2542'),
 OLDQI:(10377,'701704ca85bd2f6d4a58af3922e3b9bc3f7aed976659b6020298a45a0b57c51b'),
 OLDQS:(33594,'0db8e9ca7506db73ffa1296a96d5e42d0eef71d4738dcfcec90d3cb9b4461079'),
 OLDG:(6234,'fb234f8b090d6f6d8283489ace6a5141e60465f4732a156103c7369fe6b57448'),
 OLDGI:(8042,'18b9fe4b7091429dcb1660734f9aba4398096550f2764698b0b06c786c65e877'),
 OLDGS:(37297,'b250b47330817083f4728df606ae382a5eb8f497b03a3e13576ffb18ea548bf7'),
 EYE:(834847,'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08')}
DOCS=['AGENTS.md','notes/SOLVE_GOAL.md','notes/IDEAS.md','data/research-map.json',PLAN,'notes/PLAINTEXT_ALPHABETS.md']
WORDS=['LUMIKKI','KOLMISILM\u00c4','NOITA','SAMPO','KALEVALA','V\u00c4IN\u00c4M\u00d6INEN','ILMARINEN','LOUHI']
GEN=[('G01','TERVETULOA MATKAAJA'),('G02','HYV\u00c4\u00c4 P\u00c4IV\u00c4\u00c4, ETSIJ\u00c4'),
 ('G03','NOIDAN SALAINEN VIESTI'),('G04','KOLMISILM\u00c4N SALAISUUS'),('G05','WELCOME TO THE WORLD'),
 ('G06','GREETINGS, TRAVELLER'),('G07','A MESSAGE FOR YOU'),('G08','THE SONG OF KALEVALA')]
GROUPS={'A':{'ids':['east1','west1','east2'],'max_text':24},'B':{'ids':['east4','west4','east5'],'max_text':20}}
IDS=['east1','west1','east2','west2','east3','west3','east4','west4','east5']; LENGTHS=[99,103,118,102,137,124,119,120,114]
FRAME={'id':'F1','direction':'canonical forward','c0':'metadata ignored','first_text':'c1 at phase0',
 'header':'c1..c15,15 decoded slots','body':'c16 at absolute phase15; mask clock carries, no reset',
 'reset':'same complete C/K/q independently per original message','ending':'one char per event,no pad/drop/reset'}
RULE='C=stableunique(word+P); c[t+1]=index_P(C[(p[t]+K[t mod5]+floor(t/5)*q) mod83]); q!=0'
LIMITS=['Exact L5 progressive fixed-book adaptation,not cipher-family exclusion or Noita-authorship claim.',
 'All30 global fixed alphabets/eight unchanged words/exact SOC,GEN,KOC windows retained; unsupported text never repaired.',
 'First6 residuals identify K,q; a finite repeating prefix is not an infinite-key alias.',
 'q0 is an exact old L5 periodic-Quagmire alias and adds0 new degree6 trials.',
 'q!=0 with constant detrended b_j is degree2/LFSR<=5 ALIAS_PENDING; no queued negative imported.',
 'Nonconstant detrended b_j has degree6: (E-1)^2*Phi5,83 has order4 modulo5; this is an algebraic model distinction,not empirical evidence.',
 'L1..4 not tested because (E-1)(E^L-1) has degree<=5; only L5 here.',
 'Identical shared openings duplicate constraints,not independent confirmation.',
 'No universal no-repeat/isomorph/flatness/mod101 guarantee,blindness,key fitting,null,score or p-value.',
 'Only sustained coherent uncribbed FI/EN with ordinary from-text replay can supply SIGNAL.']

def sha(b): return hashlib.sha256(b).hexdigest()
def now(): return datetime.now(timezone.utc).isoformat()
def pin(p):
 b=p.read_bytes(); return {'bytes':len(b),'raw_SHA256':sha(b)}
def source_pin():
 b=Path(__file__).read_bytes(); lf=b.replace(b'\r\n',b'\n')
 return {'bytes':len(b),'raw_SHA256':sha(b),'canonical_LF_bytes':len(lf),'canonical_LF_SHA256':sha(lf)}
def write_json(p,x):
 p.parent.mkdir(parents=True,exist_ok=True)
 p.write_text(json.dumps(x,ensure_ascii=True,indent=2)+'\n',encoding='utf-8',newline='\n')
def pinned(root,rel):
 b=(root/rel).read_bytes(); assert (len(b),sha(b))==PINS[rel],('pin mismatch',rel)
 return b

def book(P,word):
 missing=sorted(set(word)-set(P))
 if missing: return None,missing
 C=''.join(dict.fromkeys(word+P)); assert len(C)==83 and set(C)==set(P)
 g=[P.index(ch) for ch in C]; gi=[0]*83
 for i,c in enumerate(g): gi[c]=i
 return {'C':C,'g':g,'g_inverse':gi,'C_UTF8_SHA256':sha(C.encode())},[]

def mask(K,q,n,start=0): return [(K[t%5]+(t//5)*q)%83 for t in range(start,start+n)]
def mask_oracle(K,q,n,start=0):
 out=[]; row=list(K)
 for t in range(start+n):
  if t>=start: out.append(row[t%5]%83)
  if t%5==4: row=[(x+q)%83 for x in row]
 return out

def encode(p,B,K,q,start=0): return [B['g'][(x+h)%83] for x,h in zip(p,mask(K,q,len(p),start))]
def decode(c,B,K,q,start=0): return [(B['g_inverse'][y]-h)%83 for y,h in zip(c,mask(K,q,len(c),start))]
def oracle_encode(text,P,C,K,q,start=0):
 return [P.index(C[(P.index(ch)+h)%83]) for ch,h in zip(text,mask_oracle(K,q,len(text),start))]
def oracle_decode(c,P,C,K,q,start=0):
 return ''.join(P[(C.index(P[y])-h)%83] for y,h in zip(c,mask_oracle(K,q,len(c),start)))

def identify(p,c,B):
 n=min(len(p),6); r=[(B['g_inverse'][c[i]]-p[i])%83 for i in range(n)]
 if len(r)<6: return {'class':'UNIDENTIFIED','residuals':r,'K':r[:5],'q':None,'missing_identifying_slots':list(range(len(r),6))}
 K=r[:5]; q=(r[5]-r[0])%83; beta=q*pow(5,-1,83)%83; detrended=[(K[j]-beta*j)%83 for j in range(5)]
 cls='Q0_PERIODIC_ALIAS' if not q else 'CONSTANT_B_LFSR2_ALIAS' if len(set(detrended))==1 else 'DEGREE6_CHILD'
 return {'class':cls,'residuals':r,'K':K,'q':q,'beta':beta,'detrended_b':detrended,
  'minimal_homogeneous_degree':None if not q else 2 if cls=='CONSTANT_B_LFSR2_ALIAS' else 6,
  'missing_identifying_slots':[]}

def check_all(p,c,B,key):
 assert len(p)==len(c) and len(p)>=6
 r=list(key['residuals'])+[(B['g_inverse'][c[t]]-p[t])%83 for t in range(6,len(p))]; predicted=mask(key['K'],key['q'],len(p))
 bad=[t for t in range(len(p)) if r[t]!=predicted[t]]
 return {'residuals':r,'events_available':len(p),'events_evaluated':len(p),
  'post_identification_available':max(0,len(p)-6),'post_identification_evaluated':max(0,len(p)-6),
  'matching_events':len(p)-len(bad),'status':'CONTRADICTION' if bad else 'CRIB_HIT',
  'first_failure':{'phase':bad[0],'c_index':bad[0]+1,'observed_residual':r[bad[0]],'predicted_mask':predicted[bad[0]]} if bad else None}

def controls(alphas):
 by={a['id']:a['characters'] for a in alphas}
 fixtures=[('P83-015','NOITA',[0,4,9,16,25],7,'WELCOME TO THE WORLD. FIVE STEPS CHANGE THE MASK.'),
 ('P83-016','V\u00c4IN\u00c4M\u00d6INEN',[82,0,1,0,82],82,'HYV\u00c4\u00c4 P\u00c4IV\u00c4\u00c4, ETSIJ\u00c4. SALAISUUS JATKUU T\u00c4ST\u00c4.'),
 ('P83-025','KALEVALA',[3,3,3,3,4],1,'WELCOME TO THE WORLD. Count 9876543210; keep going!'),
 ('P83-011','LOUHI',[11,27,0,45,8],41,'HYV\u00c4\u00c4 P\u00c4IV\u00c4\u00c4, ETSIJ\u00c4. HELLO, TRAVELLER! KEEP READING.')]
 fresh=[]; boundary=0
 for aid,w,K,q,text in fixtures:
  P=by[aid]; B,missing=book(P,w); assert not missing and set(text)<=set(P)
  p=[P.index(ch) for ch in text]; c=encode(p,B,K,q)
  assert c==oracle_encode(text,P,B['C'],K,q)
  key=identify(p,c,B); assert key['class']=='DEGREE6_CHILD' and key['K']==K and key['q']==q
  check=check_all(p,c,B,key); assert check['status']=='CRIB_HIT'
  decoded=decode(c,B,K,q); rendered=''.join(P[x] for x in decoded)
  assert decoded==p and rendered==text==oracle_decode(c,P,B['C'],K,q)
  parsed=[P.index(ch) for ch in rendered]
  assert encode(parsed,B,K,q)==c
  assert encode(parsed[15:],B,K,q,len(parsed[:15]))==c[15:]
  assert encode(parsed[15:],B,K,q)!=c[15:]
  for meta in (0,82): assert decode(([meta]+c)[1:],B,K,q)==p
  assert all(encode(p,B,K,q)==c for _ in range(9))
  corrupt=c[:]; corrupt[10]=(corrupt[10]+1)%83
  assert check_all(p,corrupt,B,key)['status']=='CONTRADICTION'
  h=mask(K,q,835); assert h==mask_oracle(K,q,835)
  assert h[:415]==h[415:830] and h[:415]!=h[414:829] and h[:415]!=h[416:831]
  assert all((h[t]-h[t-1]-h[t-5]+h[t-6])%83==0 for t in range(6,len(h)))
  for n in (0,1,4,5,6,9,10,14,15,16,414,415,416):
   sample=[(17*t+11)%83 for t in range(n)]; enc=encode(sample,B,K,q)
   assert decode(enc,B,K,q)==sample
   assert mask(K,q,n)==mask_oracle(K,q,n)
   assert encode(sample[15:],B,K,q,len(sample[:15]))==enc[15:]
   boundary+=1
  fresh.append({'alphabet':aid,'word':w,'K':K,'q':q,'plaintext':text,'exact_key':True,'exact_fulltext':True,
   'ordinary_full_and_body_reencryption':True,'corrupt_phase10_rejected':True,'415_wrap_and_degree6_recurrence':True})
 P=by['P83-015']; B=book(P,'NOITA')[0]; sample=list(range(25))
 q0K=[0,4,9,16,25]; key0=identify(sample,encode(sample,B,q0K,0),B)
 assert key0['class']=='Q0_PERIODIC_ALIAS'
 beta=7; constK=[(11+beta*j)%83 for j in range(5)]; q=(5*beta)%83
 lin=identify(sample,encode(sample,B,constK,q),B)
 assert lin['class']=='CONSTANT_B_LFSR2_ALIAS' and lin['detrended_b']==[11]*5
 assert mask(constK,q,416)==[(11+beta*t)%83 for t in range(416)]
 assert identify(sample[:5],encode(sample[:5],B,q0K,7),B)['class']=='UNIDENTIFIED'
 assert identify([],[],B)['class']=='UNIDENTIFIED'
 assert [pow(83,j,5) for j in range(1,5)]==[3,4,2,1]
 return {'status':'PASS','four_fresh_exact_complete_keys':4,'four_fresh_exact_fulltexts':4,'fresh':fresh,
  'independent_oracles':'incremented five-entry row mask; character-index encoder/inverse',
  'boundary_checks':boundary,'q0_exact_periodic_alias':key0,'constant_b_exact_degree2_alias':lin,
  'short_identification_no_guess':True,'order83_mod5':4,'before_Eye':True,
  'limits':'Known supplied-key implementation controls,not blind/unknown-wheel recovery or Tier2 proof.'}

def load_menu(root):
 raw={rel:pinned(root,rel) for rel in PINS if rel!=EYE}
 reg=json.loads(raw[REG]); sup=json.loads(raw[SUP]); soc=json.loads(raw[SOC]); koc=json.loads(raw[KOC])
 alphas=reg['alphabets']+sup['alphabets']; assert len(alphas)==30
 assert [a['id'] for a in alphas]==['P83-%03d'%i for i in range(1,31)]
 for a in alphas:
  P=a['characters']; assert len(P)==len(set(P))==83 and sha(P.encode())==a['UTF8_sha256']
 plan=raw[PLAN].decode('utf-8-sig')
 assert all(text in plan for _,text in GEN)
 windows=[]
 for source,entries in [('SOC',soc['cribs']),('GEN',[{'id':i,'text':s,'length_codepoints':len(s),'source_instance_ids':[]} for i,s in GEN])]:
  for x in entries:
   for group in GROUPS:
    windows.append({'source':source,'id':x['id'],'group':group,'text':x['text'],
     'length':len(x['text']),'UTF8_SHA256':sha(x['text'].encode()),'source_instance_ids':x.get('source_instance_ids',[])})
 for x in koc['cribs']:
  windows.append({'source':'KOC','id':x['id'],'group':x['group_name'],'text':x['text'],
   'length':len(x['text']),'UTF8_SHA256':sha(x['text'].encode()),'source_instance_ids':x['source_instance_ids']})
 assert len(windows)==380 and Counter(w['source'] for w in windows)=={'SOC':76,'GEN':16,'KOC':288}
 assert len({(w['source'],w['id'],w['group']) for w in windows})==380
 configs=[]; capacity=Counter()
 for a in alphas:
  for word in WORDS:
   B,missing=book(a['characters'],word)
   configs.append({'id':a['id']+'/'+word,'alphabet':a['id'],'word':word,'book':B,'word_missing':missing})
   for w in windows:
    bad_word=bool(missing); bad_crib=not set(w['text'])<=set(a['characters']); too_long=w['length']>GROUPS[w['group']]['max_text']
    capacity['nominal']+=1; capacity['unsupported_word_flag']+=bad_word; capacity['unsupported_crib_flag']+=bad_crib; capacity['overlength_flag']+=too_long
    capacity['capacity_skip' if bad_word or bad_crib or too_long else 'raw_eligible']+=1
 assert dict(capacity)['nominal']==91200 and capacity['raw_eligible']==34732 and capacity['capacity_skip']==56468,dict(capacity)
 oldq=json.loads(raw[OLDQ]); assert oldq['status']=='NOTHING' and oldq['counts']['actual_executed_tuples']==347320 and oldq['counts']['CONTRADICTION']==347320
 assert not oldq['counts']['unique_complete_semantic_keys']
 # Prior source is data only. These literal definitions establish the same book/frame/period family.
 qs=raw[OLDQS].decode('utf-8-sig')
 assert 'stableunique(word+P)' in json.dumps(oldq) and 'c0metadata,c1event0,header15' in json.dumps(oldq)
 prior={'quagmire':{'result':OLDQ,'pin':pin(root/OLDQ),'same_fixed_Ps':29,'same_words':WORDS,
  'same_sources':['SOC','GEN','KOC'],'same_frame':FRAME,'L5_eligible':34732,'all_periods_actual_contradictions':347320,
  'exact_q0_negative':'same C/P/L5/mask/framing; prior checked all whole cribs, no new child equation execution'},
  'gromark':{'result':OLDG,'pin':pin(root/OLDG),'not_same_rule':'columnar C and h[t]=h[t-5]+h[t-4]; no imported Gromark preclusion for this mask'},
  'LFSR':'queued lower-degree child; constant detrended b aliases remain ALIAS_PENDING, not negative'}
 return {'schema':'declared_progressive_quagmire83_v1','alphabets':alphas,'words':WORDS,'configs':configs,'windows':windows,
  'preflight':dict(capacity),'rule':RULE,'frame':FRAME,'groups':GROUPS,'limits':LIMITS,'prior':prior,
  'alias_policy':'After6 residuals: q0 PRIOR_PRECLUDED_Q0; q!=0 constant detrended b ALIAS_PENDING_LFSR2; scan remaining only DEGREE6_CHILD.',
  'source_counts':dict(Counter(w['source'] for w in windows))}

def gen_manifest(out):
 # Named artifacts only: no broad output traversal.
 names=['DECLARED_MENU.json','EXECUTED_SOURCE.py','ATTEMPTS.jsonl.gz','RUN_SUMMARY.json','ALIAS_HANDOFF.json','TRANSCRIPTS.json','INSPECTION.json']
 return {name:pin(out/'generated'/name) for name in names if (out/'generated'/name).is_file()}

def commands(out):
 rel='results/'+out.name; base='python scripts/tier1_crib_progressive_quagmire83.py --root . --out '+rel
 return {'dependencies':'Python3 stdlib only; exact root-relative allowlisted files and source pins',
  'fresh_prepare':base+' --stage prepare','run_once':base+' --stage run',
  'show_all_candidates':base+' --stage show','mark_only_after_actual_reading':base+' --stage mark --assessment "NO sustained uncribbed FI/EN"',
  'finalize':base+' --stage finalize','fresh_output_requirement':'Choose a fresh --out for regeneration; never overwrite historical receipts.'}

def prepare(root,out):
 assert not out.exists(),('fresh output required',str(out))
 before=source_pin(); menu=load_menu(root); cc=controls(menu['alphabets']); assert source_pin()==before
 out.mkdir(parents=True); g=out/'generated'; g.mkdir()
 write_json(g/'DECLARED_MENU.json',menu)
 (g/'EXECUTED_SOURCE.py').write_bytes(Path(__file__).read_bytes())
 write_json(out/'CONTROLS.json',cc)
 inputs={'schema':'progressive_quagmire83_inputs_v1','prepared_UTC':now(),'ownership':['scripts/tier1_crib_progressive_quagmire83.py','results/'+out.name+'/**'],
  'root_revision_context':'083cde4; docs may advance concurrently, pinned below','read_allowlist':list(dict.fromkeys(DOCS+list(PINS))),
  'input_pins':{rel:{'bytes':PINS[rel][0],'raw_SHA256':PINS[rel][1]} for rel in PINS},
  'instruction_pins':{rel:pin(root/rel) for rel in DOCS},'source_before_controls':before,'source_after_controls':source_pin(),
  'canonical_LF_compatibility':'Exact raw or canonical-LF source equality accepted; no semantic source change.',
  'model':{'rule':RULE,'frame':FRAME,'period':5,'q_nonzero':True,'alphabets':30,'words':8,'windows':380,'limits':LIMITS},
  'source_access':'Only exact named own-project files read as data; no old module or CLI executed.',
  'preflight':menu['preflight'],'prior':menu['prior'],'controls':pin(out/'CONTROLS.json'),
  'regeneration':commands(out),'generated_manifest':gen_manifest(out)}
 write_json(out/'INPUTS.json',inputs)
 print(json.dumps({'stage':'prepare','controls':'PASS','source':before,'preflight':menu['preflight'],'Eye_access':0}))

def guard(out):
 x=json.loads((out/'INPUTS.json').read_text()); s=source_pin()
 assert s['canonical_LF_SHA256']==x['source_before_controls']['canonical_LF_SHA256'],'source changed after preparation'
 assert pin(out/'CONTROLS.json')==x['controls'] and json.loads((out/'CONTROLS.json').read_text())['status']=='PASS'
 for name,p in x['generated_manifest'].items(): assert pin(out/'generated'/name)==p,('prepared artifact changed',name)
 return x

def semantic_key(aid,P,B,K,q):
 # Gauge equivalence: rotate C to P[0], subtract that rotation from all K.
 rotation=B['C'].index(P[0]); C=B['C'][rotation:]+B['C'][:rotation]
 return (aid,C,tuple((x-rotation)%83 for x in K),q,FRAME['id'])

def render_candidate(cid,a,conf,key,messages,origins):
 P=a['characters']; B=conf['book']; readings=[]
 for mid,record in messages:
  original=record['values']; cipher=original[1:]; p=decode(cipher,B,key['K'],key['q']); text=''.join(P[x] for x in p)
  parsed=[P.index(ch) for ch in text]; header=text[:15]; body=text[15:]
  full=encode(parsed,B,key['K'],key['q'])==cipher
  body_ok=encode([P.index(ch) for ch in body],B,key['K'],key['q'],len(header))==cipher[15:]
  wire=encode(p,B,key['K'],key['q'])==cipher
  assert full and body_ok and wire
  readings.append({'message':mid,'c0_metadata':original[0],'full':text,'header15':header,'body_c16':body,
   'full_slots':len(text),'header_slots':len(header),'body_slots':len(body),'UNKNOWN_positions':[],
   'ordinary_from_text_full_reencryption':full,'ordinary_from_text_carried_body_reencryption':body_ok,'numeric_wire_replay':wire})
 return {'candidate_id':cid,'alphabet':a['id'],'word':conf['word'],'actual_key':key,'C':B['C'],'origins':origins,'frame':FRAME,'messages':readings}
def run(root,out):
 inp=guard(out); g=out/'generated'; assert not (g/'RUN_SUMMARY.json').exists(),'actual run already recorded'
 # Recheck source packets without evaluating any old cipher module.
 for rel in PINS:
  if rel!=EYE: pinned(root,rel)
 menu=json.loads((g/'DECLARED_MENU.json').read_text()); alph={a['id']:a for a in menu['alphabets']}
 raw=pinned(root,EYE); data=json.loads(raw); assert isinstance(data['messages'],dict)
 messages=list(data['messages'].items()); assert [m for m,_ in messages]==IDS
 assert [len(x['values']) for _,x in messages]==LENGTHS
 assert all(isinstance(v,int) and 0<=v<83 for _,x in messages for v in x['values'])
 bymsg=dict(messages)
 for group in GROUPS.values():
  n=group['max_text']; assert len({tuple(bymsg[mid]['values'][1:1+n]) for mid in group['ids']})==1
 counts=Counter(); byword=defaultdict(Counter); byalpha=defaultdict(Counter); bysource=defaultdict(Counter); table=defaultdict(Counter)
 candidates={}; aliases=[]
 def add(conf,w,name,n=1):
  counts[name]+=n; byword[conf['word']][name]+=n; byalpha[conf['alphabet']][name]+=n; bysource[w['source']][name]+=n
  table[(conf['alphabet'],conf['word'],w['source'])][name]+=n
 attempts=g/'ATTEMPTS.jsonl.gz'
 with attempts.open('wb') as stream, gzip.GzipFile(filename='',mode='wb',fileobj=stream,mtime=0) as zipped:
  for conf in menu['configs']:
   a=alph[conf['alphabet']]; P=a['characters']; B=conf['book']
   for w in menu['windows']:
    add(conf,w,'nominal_attempts')
    bad_crib=sorted(set(w['text'])-set(P)); over=w['length']>GROUPS[w['group']]['max_text']
    row={'assumptions_reference':'generated/DECLARED_MENU.json','alphabet':a['id'],'alphabet_UTF8_SHA256':a['UTF8_sha256'],
     'word':conf['word'],'source':w['source'],'crib':w['id'],'group':w['group'],'frame':FRAME['id'],
     'crib_UTF8_SHA256':w['UTF8_SHA256'],'crib_length':w['length'],'source_instance_ids':w['source_instance_ids'],
     'book_UTF8_SHA256':B['C_UTF8_SHA256'] if B else None}
    if conf['word_missing'] or bad_crib or over:
     row.update(status='CAPACITY_SKIP',word_missing=conf['word_missing'],crib_missing=bad_crib,overlength=over,
      identifying_slots_evaluated=0,post_checks_evaluated=0,new_child_hypothesis=0)
     add(conf,w,'CAPACITY_SKIP')
    else:
     n=w['length']; p=[P.index(ch) for ch in w['text']]; mids=GROUPS[w['group']]['ids']
     cs=[bymsg[mid]['values'][1:1+n] for mid in mids]
     keys=[identify(p,c,B) for c in cs]; key=keys[0]; assert all(k==key for k in keys)
     add(conf,w,'raw_identified_tuples'); add(conf,w,'member_key_derivations',3)
     add(conf,w,'identifying_slots_evaluated',18); add(conf,w,'whole_crib_slots_available',3*n)
     available=3*(n-6); add(conf,w,'post_checks_available',available)
     row.update(actual_key=key,group_members=mids,identifying_slots_evaluated=18,post_checks_available=available)
     if key['class']=='Q0_PERIODIC_ALIAS':
      assert a['id']!='P83-030'
      row.update(status='PRIOR_PRECLUDED_Q0',post_checks_evaluated=0,new_child_hypothesis=0,
       prior_exact_tuple={'result':OLDQ,'alphabet':a['id'],'word':conf['word'],'source':w['source'],'crib':w['id'],'group':w['group'],'L':5,'frame':FRAME['id'],'K':key['K']},
       reason='Exact same whole-model q0 periodic alias; prior whole-crib contradiction reused after identification.')
      add(conf,w,'PRIOR_PRECLUDED_Q0'); add(conf,w,'post_checks_skipped_exact_alias',available)
     elif key['class']=='CONSTANT_B_LFSR2_ALIAS':
      row.update(status='ALIAS_PENDING_LFSR2',post_checks_evaluated=0,new_child_hypothesis=0,
       reason='Infinite sequence is linear beta*t+b0; lower-degree LFSR task pending, no negative imported.')
      aliases.append({'alphabet':a['id'],'word':conf['word'],'C':B['C'],'g':B['g'],'K':key['K'],'q':key['q'],
       'beta':key['beta'],'b0':key['detrended_b'][0],'source':w['source'],'crib':w['id'],'group':w['group'],'frame':FRAME,
       'remaining_whole_crib_constraints_available':available,'remaining_whole_crib_constraints_evaluated':0})
      add(conf,w,'ALIAS_PENDING_LFSR2'); add(conf,w,'post_checks_skipped_pending_alias',available)
     else:
      assert key['class']=='DEGREE6_CHILD'; add(conf,w,'new_degree6_child_tuples')
      checks=[check_all(p,c,B,key) for c in cs]; evaluated=sum(x['post_identification_evaluated'] for x in checks)
      assert evaluated==available; add(conf,w,'post_checks_evaluated',evaluated)
      status='CRIB_HIT' if all(x['status']=='CRIB_HIT' for x in checks) else 'CONTRADICTION'
      row.update(status=status,post_checks_evaluated=evaluated,new_child_hypothesis=1,member_checks=checks)
      add(conf,w,status)
      if status=='CRIB_HIT':
       sig=semantic_key(a['id'],P,B,key['K'],key['q'])
       origin={'source':w['source'],'crib':w['id'],'group':w['group'],'word':conf['word']}
       if sig in candidates: candidates[sig]['origins'].append(origin)
       else: candidates[sig]={'a':a,'conf':conf,'key':key,'origins':[origin]}
    zipped.write((json.dumps(row,ensure_ascii=True,separators=(',',':'))+'\n').encode())
 readings=[]
 for i,x in enumerate(candidates.values(),1):
  readings.append(render_candidate('PQ%04d'%i,x['a'],x['conf'],x['key'],messages,x['origins']))
 counts.update({'unique_complete_semantic_keys':len(readings),'all9_decodings':9*len(readings),
  'ordinary_full_from_text_checks':9*len(readings),'ordinary_carried_body_from_text_checks':9*len(readings),
  'numeric_wire_replays':9*len(readings),'decoded_full_slots':1027*len(readings),'decoded_body_slots':892*len(readings),
  'historical_supplied_word_credit':0})
 assert counts['nominal_attempts']==91200 and counts['CAPACITY_SKIP']==56468 and counts['raw_identified_tuples']==34732
 assert counts['raw_identified_tuples']==counts['PRIOR_PRECLUDED_Q0']+counts['ALIAS_PENDING_LFSR2']+counts['new_degree6_child_tuples']
 assert counts['new_degree6_child_tuples']==counts['CONTRADICTION']+counts['CRIB_HIT']
 assert counts['whole_crib_slots_available']==counts['identifying_slots_evaluated']+counts['post_checks_available']
 assert counts['post_checks_available']==counts['post_checks_evaluated']+counts['post_checks_skipped_exact_alias']+counts['post_checks_skipped_pending_alias']
 summary={'schema':'progressive_quagmire83_execution_v1','executed_UTC':now(),'counts':dict(counts),
  'by_word':{k:dict(v) for k,v in byword.items()},'by_alphabet':{k:dict(v) for k,v in byalpha.items()},'by_source':{k:dict(v) for k,v in bysource.items()},
  'table':[{'alphabet':k[0],'word':k[1],'source':k[2],'counts':dict(v)} for k,v in table.items()],
  'Eye':{'path':EYE,**pin(root/EYE),'schema':'ordered message records[values]','metadata_slots_excluded':9*len(readings)},
  'source_execution_pin':source_pin(),'equations':'Identifying first6 evaluated once; remaining equations computed only for retained nonconstant-b q!=0 children.',
  'shared_prefixes':'Three equal c1-prefix members checked; duplicate constraints,not independent validation.'}
 write_json(g/'RUN_SUMMARY.json',summary); write_json(g/'ALIAS_HANDOFF.json',{'status':'ALIAS_PENDING' if aliases else 'NONE','lower_degree_aliases':aliases})
 write_json(g/'TRANSCRIPTS.json',{'frame':FRAME,'candidates':readings})
 write_json(g/'INSPECTION.json',{'status':'PENDING' if readings else 'NO_COMPLETE_CHILD_CANDIDATES','candidate_ids_read':[],
  'full_outputs_read':0,'headers_read':0,'bodies_read':0,'coherent_uncribbed_passages':0,'assessment':None})
 print(json.dumps({'stage':'run','counts':dict(counts),'candidate_ids':[x['candidate_id'] for x in readings],'pending_degree2_aliases':len(aliases)}))

def show(out):
 t=json.loads((out/'generated/TRANSCRIPTS.json').read_text())
 for c in t['candidates']:
  print('CANDIDATE '+c['candidate_id']+' '+c['alphabet']+' '+c['word']+' K='+str(c['actual_key']['K'])+' q='+str(c['actual_key']['q']))
  for x in c['messages']:
   print(json.dumps({'message':x['message'],'c0_metadata':x['c0_metadata'],'FULL':x['full'],'HEADER15':x['header15'],'BODY_c16':x['body_c16']},ensure_ascii=False))
 print('END all complete candidate displays')

def mark(out,assessment):
 assert assessment,'actual reader assessment required'
 t=json.loads((out/'generated/TRANSCRIPTS.json').read_text()); n=len(t['candidates'])
 assert n,'No candidates; no reading credit may be added'
 write_json(out/'generated/INSPECTION.json',{'status':'READ','candidate_ids_read':[x['candidate_id'] for x in t['candidates']],
  'full_outputs_read':n*9,'headers_read':n*9,'bodies_read':n*9,'full_characters_read':n*1027,'body_characters_read':n*892,
  'coherent_uncribbed_passages':0,'assessment':assessment,'reader':'tier1_hashes; actual full strings reached context','read_UTC':now()})

def finalize(out):
 inp=json.loads((out/'INPUTS.json').read_text()); summary=json.loads((out/'generated/RUN_SUMMARY.json').read_text()); cc=summary['counts']
 assert source_pin()['canonical_LF_SHA256']==inp['source_before_controls']['canonical_LF_SHA256']
 reading=json.loads((out/'generated/INSPECTION.json').read_text())
 status='UNCLEAR' if cc.get('ALIAS_PENDING_LFSR2',0) or (cc['unique_complete_semantic_keys'] and reading['status']!='READ') else 'NOTHING'
 result={'schema':'progressive_quagmire83_result_v1','status':status,'fixed_rule':RULE,'frame':FRAME,'limits':LIMITS,
  'counts':cc,'by_source':summary['by_source'],'by_word':summary['by_word'],'by_alphabet':summary['by_alphabet'],
  'actual_work':'Nominal menu is capacity metadata,not executions. All eligible first6 keys identified; exact prior q0 and pending degree2 aliases do not count as new degree6 child hypotheses.',
  'prior':inp['prior'],'controls':{'status':'PASS','four_exact_keys':4,'four_exact_fulltexts':4,'receipt':pin(out/'CONTROLS.json')},
  'inspection':reading,'assessment':'No substantive uncribbed FI/EN in actually read complete child outputs.' if reading['status']=='READ' else 'No complete child candidate existed;0 plaintext reading credit.',
  'pending_alias_policy':'Any constant detrended-b aliases are only ALIAS_PENDING until lower-degree task disposition; not child negatives.',
  'source_prepared':inp['source_before_controls'],'source_executed':summary['source_execution_pin'],'source_final':source_pin(),
  'generated_manifest':gen_manifest(out),'regeneration':commands(out),'original_receipts_preserved':True}
 write_json(out/'RESULT.json',result)
 lines=['# Fixed L5 progressive Quagmire83 crib rows','',
  '91200 nominal settings; capacity and aliases are separate from actual retained degree6 equation tests. No historical supplied-word credit. Full assumptions and complete derived keys/witnesses are in the manifest-pinned attempt table.','',
  '| Alphabet | Word | Source | Nominal | Capacity | First6 identified | Prior q0 | Pending degree2 | New degree6 | Contradictions | Hits |','|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|']
 for r in summary['table']:
  v=r['counts']; values=[v.get(k,0) for k in ['nominal_attempts','CAPACITY_SKIP','raw_identified_tuples','PRIOR_PRECLUDED_Q0','ALIAS_PENDING_LFSR2','new_degree6_child_tuples','CONTRADICTION','CRIB_HIT']]
  lines.append('| '+r['alphabet']+' | '+r['word']+' | '+r['source']+' | '+' | '.join(map(str,values))+' |')
 (out/'KEY_TRIAL_ROWS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')
 print(json.dumps({'stage':'finalize','status':status,'counts':cc,'source':source_pin(),'compact_pins':{n:pin(out/n) for n in ['INPUTS.json','CONTROLS.json','RESULT.json','KEY_TRIAL_ROWS.md']},'generated_manifest':result['generated_manifest']}))

def main():
 import sys
 if hasattr(sys.stdout,'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
 ap=argparse.ArgumentParser(); ap.add_argument('--root',type=Path,default=Path('.')); ap.add_argument('--out',type=Path,required=True)
 ap.add_argument('--stage',choices=['prepare','run','show','mark','finalize'],required=True); ap.add_argument('--assessment',default='')
 x=ap.parse_args(); root=x.root.resolve(); out=x.out.resolve()
 if x.stage=='prepare': prepare(root,out)
 elif x.stage=='run': run(root,out)
 elif x.stage=='show': show(out)
 elif x.stage=='mark': mark(out,x.assessment)
 else: finalize(out)
if __name__=='__main__': main()