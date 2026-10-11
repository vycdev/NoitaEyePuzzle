#!/usr/bin/env python3
"""Fixed-Q affine F83 wheel, bounded exact known-plaintext Tier1 screen.
Independent own stdlib code; no scorer, coordinate fitting or old module run.
"""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import gzip
import hashlib
import json
from pathlib import Path
import unicodedata

M=83
REG='results/plaintext_alphabets_20261011/ALPHABETS.json'
SOC='results/sourced_opening_cribs_20261011/COMPACT_PREFIXES.json'
SOC_ORIG='results/sourced_opening_cribs_20261011/SOURCE_INSTANCES.json'
SOC_INPUT='results/sourced_opening_cribs_20261011/INPUTS.json'
SOC_RESULT='results/sourced_opening_cribs_20261011/RESULT.json'
KOC='results/kalevala_opening_cribs_20261011/COMPACT_PREFIXES.json'
KOC_RESULT='results/kalevala_opening_cribs_20261011/RESULT.json'
PRIOR='results/tier1_crib_coordinate_cycles_20261011/RESULT.json'
PRIOR_ROWS='results/tier1_crib_coordinate_cycles_20261011/KEY_TRIAL_ROWS.md'
PLAN='notes/CRIB_ATTACK_PLAN.md'
EYE='data/derived/messages.json'
PINS={REG:(78202,'1d3e180b00852c056a314abb6431c407e4e3c6ff82cda9723c124fa0538e80f0'),
 SOC:(266225,'ae204ee096a17b2f1dd6d189760c31eae837aacc689a95c27aa9c2d198692298'),
 SOC_ORIG:(127820,'a68904b326d045bdf49d52f01fd385f085484611e69639c0812fb3837f9d731d'),
 SOC_INPUT:(9001,'93eda972430ae85463e37f6fbb9434ba292434680d26207d167ca0b6771c8cb1'),
 SOC_RESULT:(21204,'f761a6492cdb069d8fd9caedf9f3358edea3c84378a834659f07f3d40a1bedc7'),
 KOC:(255952,'2f71b698ca92f38da6f5b78d8241a3a7b5331dce160fd9ee6fd23a994a70ab34'),
 KOC_RESULT:(9062,'5d2e0ff524e1121882ee5833f2f75b51ff9ce9af53f9ab43d726dad9649cece6'),
 PRIOR:(7885,'3ae94be6652790e7a4892b3dc3b2001e8b6432943e54f972e56d5ede2df826e9'),
 PRIOR_ROWS:(36751,'1b049777f253a7d453987edd5e1024ade49cc7848b06e211a29b2fdcfacb2a48'),
 PLAN:(10325,'44640c0844836cf0d047e06628f1d9832f358aa996d19c18abcf90bb88390f3f'),
 EYE:(834847,'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08')}
DOCS=['AGENTS.md','notes/SOLVE_GOAL.md','notes/IDEAS.md','data/research-map.json',PLAN,'notes/PLAINTEXT_ALPHABETS.md']
WORDS=['LUMIKKI','KOLMISILM\u00c4','NOITA','SAMPO','KALEVALA','V\u00c4IN\u00c4M\u00d6INEN','ILMARINEN','LOUHI']
GEN=[('G01','TERVETULOA MATKAAJA'),('G02','HYV\u00c4\u00c4 P\u00c4IV\u00c4\u00c4, ETSIJ\u00c4'),
 ('G03','NOIDAN SALAINEN VIESTI'),('G04','KOLMISILM\u00c4N SALAISUUS'),('G05','WELCOME TO THE WORLD'),
 ('G06','GREETINGS, TRAVELLER'),('G07','A MESSAGE FOR YOU'),('G08','THE SONG OF KALEVALA')]
GROUPS={'A':{'ids':['east1','west1','east2'],'max_text':23},'B':{'ids':['east4','west4','east5'],'max_text':19}}
IDS=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
LENGTHS=[99,103,118,102,137,124,119,120,114]
FRAME={'id':'F1','direction':'canonical forward','c0':'metadata ignored',
 'c1':'initial observed state; common label66, Q(66) held, not plaintext',
 'first_text':'c2, phase0','header':'c2..c15,14 slots','body':'c16,phase14,previous observed c15 carries; no reset',
 'message_reset':'same Q,a,b independently at each observed c1','tail':'every edge is one text; no pad,skip or ending special case'}
RULE='p[t]=a*(Q(c[t+2])-Q(c[t+1]))+b mod83; a nonzero; fixed keyword Q'
LIMITS=['Exact restriction of arbitrary-coordinate additive wheel: R=a*(Q-Q(66)),B=b; not a new cipher family.',
 'No repeats iff occurring p!=b; P[b] remains in the inventory and is logged, not deleted.',
 'Equal actions from different observed states imply Q-conjugate translation; actual isomorphs do not imply equal plaintext.',
 'Shared openings repeat constraints; three members are not independent confirmation.',
 'SOC current-English source wording and KOC public edition/case are hypotheses, not authenticated author choices.',
 'GEN phrases are unchanged GENERATED GUESS hypotheses.',
 'All nine historically exposed. No blind/fresh-key recovery or flatness/mod101/authorship claim.',
 'No null,p-value,language score,free coordinate fill or fitted-key solver. Ordinary reencryption alone is not SIGNAL.']

def sha(b): return hashlib.sha256(b).hexdigest()
def now(): return datetime.now(timezone.utc).isoformat()
def pin(p):
 b=p.read_bytes(); return {'bytes':len(b),'raw_SHA256':sha(b)}
def source_pin():
 b=Path(__file__).read_bytes(); lf=b.replace(b'\r\n',b'\n')
 return {'bytes':len(b),'raw_SHA256':sha(b),'canonical_LF_bytes':len(lf),'canonical_LF_SHA256':sha(lf)}
def write_json(path,x):
 path.parent.mkdir(parents=True,exist_ok=True)
 path.write_text(json.dumps(x,ensure_ascii=True,indent=2)+'\n',encoding='utf-8',newline='\n')
def pinned(root,rel):
 b=(root/rel).read_bytes(); assert (len(b),sha(b))==PINS[rel], ('pin mismatch',rel,len(b),sha(b))
 return b

def inv(x):
 x%=M
 if not x: raise ValueError('zero inverse')
 r,s,u,v=M,x,0,1
 while s:
  q=r//s; r,s=s,r-q*s; u,v=v,u-q*v
 assert r==1
 return u%M

def coordinate(P,word):
 assert word==unicodedata.normalize('NFC',word.upper())
 unsupported=sorted(set(word)-set(P))
 if unsupported: return None,unsupported
 order=list(dict.fromkeys(P.index(ch) for ch in word))
 order += [i for i in range(M) if i not in order]
 assert len(order)==M and set(order)==set(range(M))
 Q=[0]*M
 for position,label in enumerate(order): Q[label]=position
 return {'label_order':order,'Q':Q},[]

def semantic_R(Q,a): return [a*(x-Q[66])%M for x in Q]
def encode(p,Q,a,b,initial=66):
 assert a%M
 inverse_Q=[0]*M
 for label,z in enumerate(Q): inverse_Q[z]=label
 state=Q[initial]; out=[initial]; ai=inv(a)
 for x in p:
  state=(state+ai*(x-b))%M; out.append(inverse_Q[state])
 return out

def oracle_encode(p,Q,a,b,initial=66):
 IQ={z:label for label,z in enumerate(Q)}; ai=pow(a,M-2,M)
 return [initial]+[IQ[(Q[initial]+ai*(sum(p[:i])-i*b))%M] for i in range(1,len(p)+1)]

def decode(trace,Q,a,b):
 return [(a*(Q[v]-Q[u])+b)%M for u,v in zip(trace,trace[1:])]

def oracle_decode(trace,Q,a,b):
 out=[]
 for u,v in zip(trace,trace[1:]):
  matches=[p for p in range(M) if encode([p],Q,a,b,u)[1]==v]
  assert len(matches)==1; out.append(matches[0])
 return out

def derive(p,trace,Q):
 assert len(trace)==len(p)+1 and trace
 delta=[(Q[v]-Q[u])%M for u,v in zip(trace,trace[1:])]
 pair=next(((i,j) for i in range(len(p)) for j in range(i+1,len(p)) if delta[i]!=delta[j]),None)
 out={'events_available':len(p),'events_evaluated':len(p),'delta':delta,
  'basis_phases':list(pair) if pair else [],'a':None,'b':None,'complete_key':False,'first_failure':None}
 if pair is None:
  constant_ok=not p or all(x==p[0] for x in p)
  out['status']='UNIDENTIFIED' if constant_ok else 'CONTRADICTION_CONSTANT_DELTA'
  out['rank']=1 if p else 0
  if not constant_ok:
   j=next(i for i,x in enumerate(p) if x!=p[0]); out['first_failure']={'phase':j,'observed_p':p[j],'required_p':p[0]}
  return out
 i,j=pair; a=(p[i]-p[j])*inv(delta[i]-delta[j])%M; b=(p[i]-a*delta[i])%M
 predicted=[(a*x+b)%M for x in delta]
 failures=[{'phase':t,'observed_p':x,'predicted_p':predicted[t],'delta':delta[t]} for t,x in enumerate(p) if x!=predicted[t]]
 out.update({'rank':2,'a':a,'b':b,'a_zero':not bool(a),'basis_delta':[delta[i],delta[j]],'basis_p':[p[i],p[j]],
  'events_matching':len(p)-len(failures),'remaining_constraints_available':len(p)-2,'remaining_constraints_evaluated':len(p)-2,
  'first_failure':failures[0] if failures else None})
 out['status']='CONTRADICTION' if failures else 'A_ZERO_NONINVERTIBLE' if not a else 'COMPLETE_COMPATIBLE'
 out['complete_key']=out['status']=='COMPLETE_COMPATIBLE'
 return out

def carried_body_from_text(p,Q,a,b,initial):
 header=encode(p[:14],Q,a,b,initial)
 if len(p)<=14: return []
 return encode(p[14:],Q,a,b,header[-1])[1:]

def controls(alphas):
 P=next(x['characters'] for x in alphas if x['id']=='P83-015')
 fixtures=[('LUMIKKI',7,82,'Welcome, traveller. This is a fresh complete-key wheel control.'),
 ('NOITA',82,81,'TERVETULOA MATKAAJA. TAMA KOETEKSTI KANTAA OTSIKON.'),
 ('KOLMISILM\u00c4',3,2,'Hyv\u00e4\u00e4 p\u00e4iv\u00e4\u00e4, etsij\u00e4! T\u00e4m\u00e4 kontrolli kantaa otsikon.'),
 ('LOUHI',23,1,'A MESSAGE FOR YOU: exact body carry and final symbols survive.')]
 fresh=[]; boundary=0
 for idx,(word,a,b,text) in enumerate(fixtures):
  cfg,missing=coordinate(P,word); assert not missing; Q=cfg['Q']
  assert len(set(Q))==M and set(text)<=set(P)
  p=[P.index(ch) for ch in text]; trace=encode(p,Q,a,b)
  assert trace==oracle_encode(p,Q,a,b)
  result=derive(p[:30],trace[:31],Q)
  assert result['status']=='COMPLETE_COMPATIBLE' and (result['a'],result['b'])==(a,b)
  # Independent exhaustive affine recovery for the synthetic prefix.
  brute=[(aa,(p[0]-aa*result['delta'][0])%M) for aa in range(1,M)
   if all(x==(aa*d+(p[0]-aa*result['delta'][0]))%M for x,d in zip(p[:30],result['delta']))]
  assert brute==[(a,b)]
  decoded=decode(trace,Q,a,b); assert decoded==p==oracle_decode(trace,Q,a,b)
  rendered=''.join(P[x] for x in decoded); assert rendered==text
  parsed=[P.index(ch) for ch in rendered]
  assert encode(parsed,Q,a,b)==trace
  assert carried_body_from_text(parsed,Q,a,b,66)==trace[15:]
  assert encode(p[14:],Q,a,b,66)[1:]!=trace[15:]
  assert b not in p and all(x!=y for x,y in zip(trace,trace[1:]))
  repeated=encode([b,b],Q,a,b); assert repeated==[66,66,66]
  bad=trace[:31]; bad[18]=(bad[18]+1)%M
  altered=derive(p[:30],bad,Q)
  assert max(result['basis_phases'])<17 and altered['status'] in ('CONTRADICTION','A_ZERO_NONINVERTIBLE')
  for c0 in (0,82): assert decode(([c0]+trace)[1:],Q,a,b)==p
  assert all(encode(p,Q,a,b)==trace for _ in range(9))
  for n in (0,1,2,13,14,15,16,31,83):
   pt=[(19*t+5)%M for t in range(n)]; tr=encode(pt,Q,a,b)
   assert tr==oracle_encode(pt,Q,a,b) and decode(tr,Q,a,b)==pt
   assert carried_body_from_text(pt,Q,a,b,66)==tr[15:]
   assert len(tr)==n+1; boundary+=1
  # Conditional output isomorphism: equal actions and translated coordinate states.
  tr2=encode(p,Q,a,b,17); offset=(Q[17]-Q[66])%M; iq=cfg['label_order']
  assert [iq[(Q[c]+offset)%M] for c in trace]==tr2
  fresh.append({'id':'FRESH-%02d'%(idx+1),'P_id':'P83-015','word':word,'a':a,'b':b,'plaintext':text,
   'basis_phases':result['basis_phases'],'exact_a_b_recovery':True,'exact_fulltext':True,
   'ordinary_full_and_carried_body':True,'wrong_body_reset_differs':True,'corrupt_phase18_rejected':True,
   'no_repeat_iff_p_not_b':True,'p_equals_b_explicit_repeat_control':repeated,
   'conditional_Q_translation':True})
 Q=coordinate(P,'LUMIKKI')[0]['Q']
 assert derive([], [66],Q)['status']=='UNIDENTIFIED'
 assert derive([7],[66,5],Q)['status']=='UNIDENTIFIED'
 assert derive([7,7],[66,66,66],Q)['status']=='UNIDENTIFIED'
 assert derive([7,8],[66,66,66],Q)['status']=='CONTRADICTION_CONSTANT_DELTA'
 a0=derive([7,7],[66,5,17],Q)
 assert a0['status']=='A_ZERO_NONINVERTIBLE'
 for x in range(1,M): assert inv(x)==pow(x,M-2,M)
 assert coordinate(P,'X\u2603')[0] is None
 return {'status':'PASS','four_fresh_exact_keys':4,'four_fresh_exact_fulltexts':4,'fresh':fresh,
  'independent_oracles':'cumulative closed encoder; exhaustive one-event inverse and affine recovery',
  'boundary_checks':boundary,'inverse_checks':82,'constant_delta_unidentified_and_contradiction':True,
  'a0_rejection':a0,'unsupported_word_no_repair':True,'pre_Eye_controls':True,
  'limits':'Known supplied-key controls, not a blinded solver gate or unknown-coordinate recovery.'}


def load_menu(root):
 reg=json.loads(pinned(root,REG)); soc=json.loads(pinned(root,SOC)); koc=json.loads(pinned(root,KOC))
 for rel in (SOC_ORIG,SOC_INPUT,SOC_RESULT,KOC_RESULT): pinned(root,rel)
 prior=json.loads(pinned(root,PRIOR)); prior_text=pinned(root,PRIOR_ROWS).decode('utf-8-sig')
 note=pinned(root,PLAN).decode('utf-8-sig')
 assert prior['equation']=='p[t]=R(c[t+2])-R(c[t+1])+B mod83; arbitrary bijection R:labels0..82->F83; common B0..82'
 assert prior['counts']['contradictory_attempts']==124 and prior['counts']['partial_compatible_attempts']==4
 parents={}
 for line in prior_text.splitlines():
  cells=[x.strip() for x in line.split('|')[1:-1]]
  if len(cells)==9 and cells[0].startswith('P83-'):
   parents[(cells[1],cells[2],cells[3])]={'attempt_id':cells[0],'status':cells[4],
    'parent_result':PRIOR,'parent_rows':PRIOR_ROWS,'zero_new_execution_credit':True}
 assert len(parents)==464
 assert sum(v['status']=='NOTHING:coordinate_contradiction' for v in parents.values())==124
 alphas=reg['alphabets']; assert len(alphas)==29
 for x in alphas:
  assert len(x['characters'])==len(set(x['characters']))==M
  assert sha(x['characters'].encode('utf-8'))==x['UTF8_sha256']
 windows=[]
 for c in soc['cribs']:
  assert len(c['text'])==c['length_codepoints'] and sha(c['text'].encode())==c['UTF8_sha256']
  for group in GROUPS:
   windows.append({'id':c['id'],'source':'SOC','group':group,'text':c['text'],
    'UTF8_SHA256':c['UTF8_sha256'],'source_instance_ids':c['source_instance_ids'],
    'provenance':'unchanged current-English source-prefix packet, original/case hypotheses; not authenticated October wording'})
 for ident,text in GEN:
  assert ident in note and text in note
  for group in GROUPS:
   windows.append({'id':ident,'source':'GEN','group':group,'text':text,'UTF8_SHA256':sha(text.encode()),
    'source_instance_ids':[],'provenance':'unchanged GENERATED GUESS from CRIB_ATTACK_PLAN'})
 assert len(koc['cribs'])==288
 koc_capacity=Counter()
 for c in koc['cribs']:
  assert len(c['text'])==c['length_codepoints'] and sha(c['text'].encode())==c['UTF8_sha256']
  group=c['group_name']; assert group in GROUPS
  fits=len(c['text'])<=GROUPS[group]['max_text']
  koc_capacity['within_maximum' if fits else 'overlength']+=1
  windows.append({'id':c['id'],'source':'KOC','group':group,'text':c['text'],'UTF8_SHA256':c['UTF8_sha256'],
   'source_instance_ids':c['source_instance_ids'],'source_capacity_field':c['capacity'],
   'case_aliases':c['case_aliases'],'provenance':'unchanged exact group-specific cached Kalevala opening window'})
 assert koc_capacity==Counter({'within_maximum':32,'overlength':256})
 assert len(windows)==380
 configs=[]
 for alpha in alphas:
  for index,word in enumerate(WORDS,1):
   cfg,missing=coordinate(alpha['characters'],word)
   configs.append({'id':alpha['id']+'-W%02d'%index,'alphabet_id':alpha['id'],'word_id':'W%02d'%index,
    'word':word,'word_UTF8_SHA256':sha(word.encode()),'unsupported_word_characters':missing,
    'coordinate':cfg,'Q_recipe':'stableunique(P.index(keyword chars)),then remaining0..82; Q=inverse position',
    'source_word_provenance':'eight unchanged NFC-uppercase lore words recorded in current ledger'})
 alpha_by={a['id']:a for a in alphas}
 counts=Counter(); bysource={s:Counter() for s in ('SOC','GEN','KOC')}
 for cfg in configs:
  P=alpha_by[cfg['alphabet_id']]['characters']
  for c in windows:
   missing=sorted(set(c['text'])-set(P)); overlength=len(c['text'])>GROUPS[c['group']]['max_text']
   parent=parents.get((cfg['alphabet_id'],c['group'],c['id'])) if c['source']=='GEN' else None
   precluded=bool(parent and parent['status']=='NOTHING:coordinate_contradiction')
   reasons=[]
   if cfg['unsupported_word_characters']: reasons.append('unsupported_word')
   if missing: reasons.append('unsupported_crib')
   if overlength: reasons.append('overlength')
   status='INELIGIBLE' if reasons else 'PRECLUDED_PRIOR_PARENT' if precluded else 'NEW_ELIGIBLE'
   counts['nominal']+=1; counts[status]+=1; bysource[c['source']][status]+=1
   if precluded: counts['nominal_prior_proof_references']+=1
   for reason in reasons: counts['flag_'+reason]+=1
 assert counts['nominal']==88160
 assert counts['nominal_prior_proof_references']==992
 return {'alphabets':alphas,'configs':configs,'windows':windows,'parent_tuples':[
  dict(v,alphabet_id=k[0],group=k[1],crib_id=k[2]) for k,v in parents.items()],
  'preflight_counts':dict(counts),'preflight_by_source':{k:dict(v) for k,v in bysource.items()},
  'KOC_source_window_lengths':dict(koc_capacity),
  'KOC_preaccess_clarification':'Root initial all-KOC-overlength inference corrected before Eye. Exactly32 unchanged groupA length20..23 windows permitted; remaining114 A24 and142 B20 are overlength. No trimming, new text or frame change.'}

def manifest(out):
 rels=['generated/EXECUTED_SOURCE.py','generated/DECLARED_MENU.json']
 for rel in ('generated/ATTEMPTS.jsonl.gz','generated/RUN_SUMMARY.json','generated/TRANSCRIPTS.json','generated/INSPECTION.json'):
  if (out/rel).exists(): rels.append(rel)
 return {rel:pin(out/rel) for rel in rels}

def fresh_commands():
 base='python scripts/tier1_crib_keyword_affine_wheel.py --root . --out results/tier1_crib_keyword_affine_wheel_20261011_fresh'
 return {'working_directory':'repository root','choose_fresh_directory':True,
  'commands':[base+' --stage prepare',base+' --stage run',base+' --stage show',base+' --stage finalize'],
  'manual_read_policy':'If candidates exist, show every FULL/header14/body and mark only actual readings before finalize. Unread candidates remain UNCLEAR.',
  'dependencies':['Python3 stdlib only'],'random_seeds':None}

def prepare(root,out):
 assert not out.exists(), 'fresh output directory required'
 menu=load_menu(root)
 ctrl=controls(menu['alphabets'])
 out.mkdir(parents=True); (out/'generated').mkdir()
 b=Path(__file__).read_bytes(); (out/'generated/EXECUTED_SOURCE.py').write_bytes(b)
 write_json(out/'CONTROLS.json',ctrl)
 menu.update({'declared_at':now(),'source_pin':source_pin(),'rule':RULE,'frame':FRAME,'groups':GROUPS,
  'limits':LIMITS,'identification':'lexicographically earliest two distinct delta rows; unique a,b; a!=0; all equations checked',
  'parent_relation':'R(c)=a*(Q(c)-Q(66)),B=b; all124 parent GEN contradictions preclude every keyword restriction',
  'alias_identity':'fixed ordered P/full83 semantic R=a*(Q-Q(66))/b/frame; retain literal aliases',
  'success':'sustained coherent uncribbed FI/EN under one complete key with ordinary from-text reencryption'})
 write_json(out/'generated/DECLARED_MENU.json',menu)
 rels=DOCS+[REG,SOC,SOC_ORIG,SOC_INPUT,SOC_RESULT,KOC,KOC_RESULT,PRIOR,PRIOR_ROWS]
 inputs={'schema':'tier1-fixed-Q-affine-wheel-inputs-v1','status':'PREPARED BEFORE EYE','root':root.as_posix(),
  'source_worktree':Path(__file__).resolve().parents[1].as_posix(),
  'owned_paths':['scripts/tier1_crib_keyword_affine_wheel.py','results/tier1_crib_keyword_affine_wheel_20261011/**'],
  'exact_read_allowlist':rels+[EYE,'scripts/tier1_crib_coordinate_cycles.py (read-only preflight; never import/execute)'],
  'source_input_pins':{r:pin(root/r) for r in rels},'source_pin':source_pin(),
  'expected_Eye_pin':{'bytes':PINS[EYE][0],'raw_SHA256':PINS[EYE][1]},
  'controls':pin(out/'CONTROLS.json'),'preflight_counts':menu['preflight_counts'],
  'preflight_by_source':menu['preflight_by_source'],'KOC_preaccess_clarification':menu['KOC_preaccess_clarification'],
  'duplicate_preflight':'Fixed-Q complete-key restriction of hidden additive wheel,not family novelty or new framing. Previous82 literal palettes/Unicode-residue coordinates differ. Prior124 exact GEN contradictions retained as zero-execution parent preclusions.',
  'limits':LIMITS,'generated_manifest':manifest(out),'portable_FRESH_REGEN':fresh_commands()}
 write_json(out/'INPUTS.json',inputs)
 print(json.dumps({'stage':'prepare','source_pin':source_pin(),'controls':{'status':'PASS','fresh_exact_keys':4,'fresh_exact_texts':4},
  'preflight_counts':menu['preflight_counts'],'by_source':menu['preflight_by_source'],'KOC_capacity':menu['KOC_source_window_lengths']},indent=2))

def guard(out):
 inputs=json.loads((out/'INPUTS.json').read_text()); b=(out/'generated/EXECUTED_SOURCE.py').read_bytes()
 assert sha(Path(__file__).read_bytes().replace(b'\r\n',b'\n'))==sha(b.replace(b'\r\n',b'\n'))
 assert pin(out/'CONTROLS.json')==inputs['controls'] and json.loads((out/'CONTROLS.json').read_text())['status']=='PASS'
 for rel in ('generated/EXECUTED_SOURCE.py','generated/DECLARED_MENU.json'):
  assert pin(out/rel)==inputs['generated_manifest'][rel]
 return inputs,json.loads((out/'generated/DECLARED_MENU.json').read_text())


def run(root,out):
 inputs,menu=guard(out)
 assert not (out/'generated/RUN_SUMMARY.json').exists(), 'one actual execution only'
 for rel in (REG,SOC,KOC,PRIOR,PRIOR_ROWS): pinned(root,rel)
 # Canonical Eye access only after control/source guards.
 data=json.loads(pinned(root,EYE)); records=data['messages']
 assert isinstance(records,dict) and list(records)==IDS
 values={i:r['values'] for i,r in records.items()}
 assert [len(values[i]) for i in IDS]==LENGTHS
 assert all(type(x) is int and 0<=x<M for xs in values.values() for x in xs)
 for group in GROUPS.values():
  shared=[values[i][1:group['max_text']+2] for i in group['ids']]
  assert shared[0]==shared[1]==shared[2]
 alpha_by={a['id']:a for a in menu['alphabets']}
 parents={(x['alphabet_id'],x['group'],x['crib_id']):x for x in menu['parent_tuples']}
 total=Counter(); bysource={s:Counter() for s in ('SOC','GEN','KOC')}
 byword={w:Counter() for w in WORDS}; byalpha={a['id']:Counter() for a in menu['alphabets']}
 table=defaultdict(Counter); survivors={}; proposed_keys=set()
 member_records=eq_available=eq_evaluated=remaining_available=remaining_evaluated=0
 g=out/'generated'; started=now()
 with (g/'ATTEMPTS.jsonl.gz').open('wb') as f:
  with gzip.GzipFile(filename='',mode='wb',fileobj=f,mtime=0) as gz:
   for cfg in menu['configs']:
    alpha=alpha_by[cfg['alphabet_id']]; P=alpha['characters']; Q=cfg['coordinate']['Q'] if cfg['coordinate'] else None
    for crib in menu['windows']:
     ident='T%06d'%(total['nominal_attempts']+1); group=GROUPS[crib['group']]
     unsupported=sorted(set(crib['text'])-set(P)); overlength=len(crib['text'])>group['max_text']
     parent=parents.get((alpha['id'],crib['group'],crib['id'])) if crib['source']=='GEN' else None
     precluded=bool(parent and parent['status']=='NOTHING:coordinate_contradiction')
     flags=[]
     if cfg['unsupported_word_characters']: flags.append('unsupported_word')
     if unsupported: flags.append('unsupported_crib')
     if overlength: flags.append('overlength')
     record={'attempt_id':ident,'config_id':cfg['id'],'word':cfg['word'],'alphabet_id':alpha['id'],
      'fixed_alphabet_order_SHA256':sha(P.encode()),'crib_id':crib['id'],'source':crib['source'],
      'crib_exact_text':crib['text'],'crib_UTF8_SHA256':crib['UTF8_SHA256'],'source_instance_ids':crib['source_instance_ids'],
      'group':crib['group'],'group_members':group['ids'],'crib_length':len(crib['text']),
      'shared_maximum_text_events':group['max_text'],'unsupported_word_characters':cfg['unsupported_word_characters'],
      'unsupported_crib_characters':unsupported,'capacity_flags':flags,'rule_id':'KW-AFF-WHEEL83-V1','frame_id':'F1',
      'all_assumptions_reference':'generated/DECLARED_MENU.json: exact alphabet/config/window/frame/rule/limits',
      'prior_parent_tuple':parent,'prior_superset_precludes':precluded,'new_execution_credit':0,
      'basis_derived_a_b':None,'unused_P_b':None,'members':[],'candidate_id':None}
     total['nominal_attempts']+=1
     if precluded: total['nominal_prior_proof_references']+=1
     for flag in flags: total['flag_'+flag]+=1
     if flags:
      status='INELIGIBLE'; record['outcome']='UNCLEAR source capacity/window; no repair or trial'
     elif precluded:
      status='PRECLUDED_PRIOR_PARENT'; record['outcome']='NOTHING by exact earlier arbitrary-R contradiction; zero new execution'
     else:
      total['new_executed_attempts']+=1; record['new_execution_credit']=1
      p=[P.index(ch) for ch in crib['text']]; record['plaintext_indices']=p
      results=[]
      for msgid in group['ids']:
       trace=values[msgid][1:len(p)+2]
       result=derive(p,trace,Q); result['message_id']=msgid; result['observed_cipher_trace']=trace
       results.append(result); member_records+=1
       eq_available+=result['events_available']; eq_evaluated+=result['events_evaluated']
       remaining_available+=result.get('remaining_constraints_available',0)
       remaining_evaluated+=result.get('remaining_constraints_evaluated',0)
      assert len({x['status'] for x in results})==1
      record['members']=results; status=results[0]['status']; first=results[0]
      if first['a'] is not None:
       record['basis_derived_a_b']={'a':first['a'],'b':first['b']}
       record['unused_P_b']={'index':first['b'],'character':P[first['b']],'codepoint':ord(P[first['b']]),
        'meaning':'This character would cause an adjacent repeat; it is retained, not excluded from the inventory.'}
       if first['a']:
        R=semantic_R(Q,first['a']); proposed_keys.add((P,tuple(R),first['b']))
        record['basis_derived_semantic_R']=R
      if status=='COMPLETE_COMPATIBLE':
       assert all((r['a'],r['b'])==(first['a'],first['b']) for r in results)
       a,b=first['a'],first['b']; R=semantic_R(Q,a); tk=(P,tuple(R),b)
       if tk not in survivors:
        survivors[tk]={'id':'K%04d'%(len(survivors)+1),'alphabet_id':alpha['id'],'characters':P,
         'ordered_codepoints':[ord(ch) for ch in P],'semantic_R':R,'b':b,
         'unused_P_b':record['unused_P_b'],'representative_config_id':cfg['id'],'representative_Q':Q,
         'representative_word':cfg['word'],'representative_a':a,'aliases':[],'frame':FRAME,'messages':[]}
       c=survivors[tk]; c['aliases'].append({'attempt_id':ident,'config_id':cfg['id'],'word':cfg['word'],
        'a':a,'b':b,'crib_id':crib['id'],'source':crib['source'],'group':crib['group']})
       record['candidate_id']=c['id']; record['outcome']='CRIB HIT compatibility only, not readable solution'
      elif status=='UNIDENTIFIED': record['outcome']='UNIDENTIFIED: do not choose a or b'
      else: record['outcome']='NOTHING for exact fixed complete tuple; all equations assessed'
     record['status']=status
     total[status]+=1; bysource[crib['source']][status]+=1; byword[cfg['word']][status]+=1
     byalpha[alpha['id']][status]+=1; table[(cfg['id'],cfg['word'],alpha['id'],crib['source'])][status]+=1
     gz.write((json.dumps(record,ensure_ascii=True,separators=(',',':'))+'\n').encode('utf-8'))
 transcripts=[]
 for c in survivors.values():
  P=c['characters']; Q=c['representative_Q']; a=c['representative_a']; b=c['b']
  for msgid in IDS:
   raw=values[msgid]; trace=raw[1:]; decoded=decode(trace,Q,a,b)
   text=''.join(P[x] for x in decoded); parsed=[P.index(ch) for ch in text]
   ordinary=encode(parsed,Q,a,b,raw[1])==trace
   contextual=carried_body_from_text(parsed,Q,a,b,raw[1])==raw[16:]
   assert ordinary and contextual and parsed==decoded
   c['messages'].append({'id':msgid,'c0_metadata':raw[0],'c1_initial_observed':raw[1],
    'full':text,'header14':text[:14],'body':text[14:],'full_codepoints':[ord(ch) for ch in text],
    'plaintext_indices':decoded,'full_slots':len(text),'header_slots':len(text[:14]),'body_slots':len(text[14:]),
    'UNKNOWN_slots':0,'ordinary_full_from_text_reencryption':ordinary,
    'ordinary_contextual_body_from_text_reencryption':contextual,
    'numeric_trace_replay_not_used_as_ordinary_credit':True})
  transcripts.append(c)
 write_json(g/'TRANSCRIPTS.json',{'schema':'fixed-Q-affine-wheel-transcripts-v1','frame':FRAME,'candidates':transcripts})
 write_json(g/'INSPECTION.json',{'status':'PENDING' if transcripts else 'NO CANDIDATES','candidate_judgments':{},
  'read_scope':{'complete_keys':0,'full_messages':0,'header14_messages':0,'body_messages':0},
  'note':'No automatic reading credit; compatibility and ordinary reencryption are not SIGNAL.'})
 summary={'started_at':started,'finished_at':now(),'source_pin':source_pin(),'Eye_pin':pin(root/EYE),
  'schema':'ordered messages DICT; each message record values list; canonical numerical labels',
  'counts':dict(total),'by_source':{k:dict(v) for k,v in bysource.items()},
  'by_word':{k:dict(v) for k,v in byword.items()},'by_alphabet':{k:dict(v) for k,v in byalpha.items()},
  'member_derivations':member_records,'events_available':eq_available,'events_evaluated':eq_evaluated,
  'remaining_postbasis_constraints_available':remaining_available,'remaining_postbasis_constraints_evaluated':remaining_evaluated,
  'distinct_proposed_complete_semantic_keys_before_crib_filter':len(proposed_keys),
  'actual_compatible_complete_keys':len(transcripts),'all9_decode_sets':len(transcripts),
  'full_message_decodes':len(transcripts)*9,'ordinary_full_from_text_checks':len(transcripts)*9,
  'ordinary_contextual_body_from_text_checks':len(transcripts)*9,
  'decoded_full_slots':sum(m['full_slots'] for c in transcripts for m in c['messages']),
  'decoded_body_slots':sum(m['body_slots'] for c in transcripts for m in c['messages']),
  'new_historical_supplied_word_pair_credit':0,'source_and_settings_unchanged_after_prepare':True,
  'parent_preclusions_zero_execution':True,'group_member_constraints_not_independent':True,
  'candidate_aliases':{c['id']:c['aliases'] for c in transcripts}}
 assert total['nominal_attempts']==menu['preflight_counts']['nominal']==88160
 assert total['new_executed_attempts']==menu['preflight_counts']['NEW_ELIGIBLE']
 assert total['INELIGIBLE']==menu['preflight_counts']['INELIGIBLE']
 assert total['PRECLUDED_PRIOR_PARENT']==menu['preflight_counts']['PRECLUDED_PRIOR_PARENT']
 assert eq_available==eq_evaluated and remaining_available==remaining_evaluated
 write_json(g/'RUN_SUMMARY.json',summary)
 header='# Fixed-Q affine wheel literal-key/source summary\n\nOne summary row per fixed P83/literal word/source. Every nominal tuple,capacity reason,prior exact parent reference,actual a/b,basis,witness and semantic coordinate map is retained in manifest-listed generated/ATTEMPTS.jsonl.gz. These summaries do not add independent key or execution credit for aliases.\n\n|Config|Word|P83|Source|Nominal|Ineligible|Prior precluded|New executed|Contradiction|a0 reject|Unidentified|Crib hit|\n|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|\n'
 rows=[]
 for (cid,word,aid,src),counts in table.items():
  nominal=sum(counts.values()); inactive=counts['INELIGIBLE']+counts['PRECLUDED_PRIOR_PARENT']
  rows.append('|'+ '|'.join([cid,word,aid,src,str(nominal),str(counts['INELIGIBLE']),str(counts['PRECLUDED_PRIOR_PARENT']),
   str(nominal-inactive),str(counts['CONTRADICTION']+counts['CONTRADICTION_CONSTANT_DELTA']),
   str(counts['A_ZERO_NONINVERTIBLE']),str(counts['UNIDENTIFIED']),str(counts['COMPLETE_COMPATIBLE'])])+'|')
 (out/'KEY_TRIAL_ROWS.md').write_text(header+'\n'.join(rows)+'\n',encoding='utf-8',newline='\n')
 result={'schema':'tier1-fixed-Q-affine-wheel-result-v1','status':'PENDING READING' if transcripts else 'NOTHING',
  'numerical_line':str(total['nominal_attempts'])+' nominal / '+str(total['new_executed_attempts'])+' new eligible / '+str(total['PRECLUDED_PRIOR_PARENT'])+' prior preclusions / '+str(len(transcripts))+' complete compatible keys',
  'source_worktree':Path(__file__).resolve().parents[1].as_posix(),'source_pin':source_pin(),
  'INPUTS_pin':pin(out/'INPUTS.json'),'CONTROLS_pin':pin(out/'CONTROLS.json'),
  'execution':summary,'rule':RULE,'frame':FRAME,'parent_relation':'R=a*(Q-Q(66)),B=b',
  'KOC_preaccess_clarification':menu['KOC_preaccess_clarification'],'reading_status':'PENDING' if transcripts else 'NO CANDIDATES',
  'limits':LIMITS,'generated_manifest':manifest(out),'portable_FRESH_REGEN':fresh_commands()}
 write_json(out/'RESULT.json',result)
 print(json.dumps({'stage':'run','status':result['status'],'counts':summary['counts'],
  'by_source':summary['by_source'],'member_derivations':member_records,'events_available':eq_available,'events_evaluated':eq_evaluated,
  'distinct_proposed_complete_semantic_keys_before_filter':len(proposed_keys),
  'compatible_complete_keys':len(transcripts),'full_decodes':len(transcripts)*9},indent=2))

def show(out,candidate):
 p=json.loads((out/'generated/TRANSCRIPTS.json').read_text())
 for c in p['candidates']:
  if candidate not in ('ALL',c['id']): continue
  print('\nCANDIDATE '+c['id']+' '+c['alphabet_id']+' '+c['representative_word']+' a='+str(c['representative_a'])+' b='+str(c['b']))
  for m in c['messages']:
   print('\n'+m['id']+' C0 META '+str(m['c0_metadata'])+' C1 STATE '+str(m['c1_initial_observed']))
   print('FULL '+json.dumps(m['full'],ensure_ascii=False))
   print('HEADER14 '+json.dumps(m['header14'],ensure_ascii=False))
   print('CONTEXTUAL BODY '+json.dumps(m['body'],ensure_ascii=False))
 if not p['candidates']: print('No complete compatible candidate; zero decoded outputs and reading credit.')

def mark(out,candidate,judgment):
 packet=json.loads((out/'generated/TRANSCRIPTS.json').read_text())
 selected=[c['id'] for c in packet['candidates'] if candidate in ('ALL',c['id'])]
 assert selected, 'nothing to mark'
 path=out/'generated/INSPECTION.json'; r=json.loads(path.read_text())
 for ident in selected: r['candidate_judgments'][ident]={'judgment':judgment,'read_at':now(),'all9_full_header14_body_actually_read':True}
 n=len(r['candidate_judgments']); r['read_scope']={'complete_keys':n,'full_messages':n*9,'header14_messages':n*9,'body_messages':n*9}
 r['status']='COMPLETE' if n==len(packet['candidates']) else 'PARTIAL'
 write_json(path,r); print(json.dumps(r,indent=2))

def finalize(out):
 guard(out); result=json.loads((out/'RESULT.json').read_text()); reading=json.loads((out/'generated/INSPECTION.json').read_text())
 actual=result['execution']['actual_compatible_complete_keys']; read=reading['read_scope']['complete_keys']
 if any(x['judgment']=='SIGNAL' for x in reading['candidate_judgments'].values()): status='SIGNAL'
 elif read<actual: status='UNCLEAR: unread complete candidates'
 else: status='NOTHING'
 result['status']=status; result['actual_read_scope']=reading['read_scope']; result['unread_complete_keys']=actual-read
 result['reading_status']=reading['status']; result['finalized_at']=now(); result['generated_manifest']=manifest(out)
 result['conclusion']='No complete key survives this exact fixed keyword/coordinate/alphabet/crib menu.' if not actual else 'Readability limited to actually marked candidates; uninspected outputs remain UNCLEAR.'
 write_json(out/'RESULT.json',result)
 print(json.dumps({'stage':'finalize','status':status,'source_pin':source_pin(),'numerical_line':result['numerical_line'],
  'actual_read_scope':result['actual_read_scope'],'compact_pins':{x:pin(out/x) for x in ('INPUTS.json','CONTROLS.json','RESULT.json','KEY_TRIAL_ROWS.md')},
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
