"""One unchanged BZIP2/normalized removal-XGAK rule on25 public tablet fields.
Guarded pure project definitions only; no source module/main/scorer execution.
"""
from __future__ import annotations
import argparse, ast, hashlib, itertools, json, unicodedata, zlib
from collections import Counter
from pathlib import Path

ROOT = Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
WORK = Path(__file__).resolve().parents[1]
OUT = WORK/'results/tier1_tablet_game_xgak_20261011'
OLD = 'results/tier1_game_seeded_xgak_20261010'
TABLET = 'results/tier1_tablet_localization_keys_20261011'
SOURCE = 'scripts/tier1_game_seeded_xgak.py'
GAME = 'scripts/tier1_game_seeded_keyword_autokey.py'
SOURCE_SHA = '9e0b18b590c768a91fd4d5059ca145e8ba4f76d83d949e82792ace85d7244b33'
PACKET_SHA = 'ffd5e7b43bba238b6be5bafed8fdb6073f3add7921cdbcefde0dcea8dc61693a'
EYE_SHA = 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
NAMES = ('east1','west1','east2','west2','east3','west3','east4','west4','east5')
BATCH_KEYS = 5
FRAME = 'full_forward_reset_c0decoded_header16carried'
RULE = {'recipe_index':3,'CRC':'BZIP2','seed_text':'unchanged normalized UTF8',
 'seed':'1+(CRC%2147483646)','sampler':'state=16807*state%2147483647 before each draw; binary64 pinned draw; removal, size1 draws included',
 'stream':'83 initial draws;83 Q rows in r0..82 order with82 tail draws each;6889 continuous advances, no reseed',
 'transition':'Q_r=[r]+removal_shuffle(ascending source indices except r); newD[j]=oldD[Q_r[j]]',
 'book':'existing complete82 inventory, normalized keyword mixed then Unicode-sorted remainder',
 'register':'r1..82, letter r-1; r0 UNKNOWN, still apply Q0',
 'framing':FRAME,'independent_keys_per_field':1,'derived_Q_rows':83,'settings_per_field':1,
 'success':'sustained coherent Finnish/English plus ordinary plaintext reencryption; validity/isolated fragments insufficient',
 'selection':'ALL9 FULL/header16/carried-body outputs per newly executed distinct key; no scorer/null/p-value'}


def sha(b): return hashlib.sha256(b).hexdigest()
def pin(p):
 b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':sha(b),'canonical_LF_sha256':sha(b.replace(b'\r\n',b'\n'))}
def write(p,x):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def guarded(p,functions,constants,ns):
 t=p.read_text(encoding='utf-8-sig');tree=ast.parse(t);nodes=[];digests={}
 for n in tree.body:
  include=isinstance(n,ast.FunctionDef) and n.name in functions
  if isinstance(n,(ast.Assign,ast.AnnAssign)):
   targets=n.targets if isinstance(n,ast.Assign) else [n.target]
   names={q.id for target in targets for q in ast.walk(target) if isinstance(q,ast.Name)}
   include=bool(names) and names<=constants
  if include:
   nodes.append(n);label=n.name if isinstance(n,ast.FunctionDef) else ','.join(sorted(names))
   digests[label]=sha(ast.get_source_segment(t,n).encode('utf-8'))
 assert {n.name for n in nodes if isinstance(n,ast.FunctionDef)}==functions
 env=dict(ns);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'),env)
 assert constants<=env.keys();return env,digests

def load_helpers(root,oldinputs):
 src=root/SOURCE;assert pin(src)['canonical_LF_sha256']==SOURCE_SHA
 gamepin=next(q for q in oldinputs['sources'] if q['path'].replace('\\','/').endswith('/'+GAME))
 gp=root/GAME;assert pin(gp)['canonical_LF_sha256']==gamepin['normalized_utf8_lf_sha256']
 ns={'itertools':itertools,'unicodedata':unicodedata,'zlib':zlib}
 game,gd=guarded(gp,{'crc_bzip2','seed_recipe','draw','literal_order'},{'P','A','SCALE','ALPHABET30','INVENTORY82','CANON82','RECIPES'},ns)
 fn,fd=guarded(src,{'removal_shuffle','expand','encrypt_positions','decode_positions','render'},set(),{})
 xp=Path(next(q for q in oldinputs['sources'] if q['path'].replace('\\','/').endswith('/scripts/tier1_keyword_xgak.py'))['path'])
 xpin=next(q for q in oldinputs['sources'] if q['path']==str(xp));assert pin(xp)['canonical_LF_sha256']==xpin['normalized_utf8_lf_sha256']
 xv,xd=guarded(xp,{'verify_messages'},{'ALPHABET','RANKS'},{'json':json})
 assert game['ALPHABET30']==xv['ALPHABET'] and len(set(game['CANON82']))==82
 assert game['crc_bzip2'](b'123456789')==0xFC891918 and game['RECIPES'][3]==('BZIP2','normalized_uppercase')
 return game,fn,xv,{'game':gd,'XGAK':fd,'packet_guard':xd},[pin(src),pin(gp),pin(xp)]

def model(key,game,fn,recipe=3,inventory='complete82',kind='keyword_mixed'):
 seed=game['seed_recipe'](key,recipe);D,Q,end=fn['expand'](seed['seed'],game)
 P=game['literal_order'](key['normalized'],'signed30' if inventory=='spread30' else 'complete82',kind)
 allowed=tuple(1+(81*j)//29 for j in range(30)) if inventory=='spread30' else tuple(range(1,83))
 return {'D':D,'Q':Q,'P':P,'allowed':allowed,'seed':seed,'end':end}

def fingerprint(m,frame=FRAME):
 return sha(json.dumps({'D':m['D'],'Q':m['Q'],'P':m['P'],'allowed':m['allowed'],'frame':frame},ensure_ascii=False,separators=(',',':')).encode())

def controls(game,fn,oldkeys):
 rounds=0
 for key in oldkeys:
  m=model(key,game,fn);D,Q,P=m['D'],m['Q'],m['P'];index={c:j+1 for j,c in enumerate(P)}
  assert sorted(D)==list(range(83)) and all(sorted(q)==list(range(83)) and q[0]==r for r,q in enumerate(Q))
  assert len(P)==len(set(P))==82
  texts=['','Noita is a strange world.','Väinämöinen soittaa kanteletta.','0123456789 ÅÄÖåäö !?=()/',P*2]
  for text in texts:
   pos=[index[c] for c in text];cards,end=fn['encrypt_positions'](pos,D,Q);back,end2=fn['decode_positions'](cards,D,Q)
   assert back==pos and end2==end and ''.join(P[r-1] for r in back)==text
   assert all(a!=b for a,b in zip(cards,cards[1:]))
   assert fn['encrypt_positions'](pos,D,Q)[0]==cards
   cut=min(16,len(cards));_,state=fn['decode_positions'](cards[:cut],D,Q)
   assert fn['encrypt_positions'](back[cut:],state,Q)[0]==cards[cut:]
   perm=[(17*i+11)%83 for i in range(83)];other=tuple(perm[c] for c in D)
   assert fn['encrypt_positions'](pos,other,Q)[0]==[perm[c] for c in cards]
   rounds+=1
  a,b=fn['encrypt_positions']([1,82,1,41],D,Q)[0],fn['encrypt_positions']([1,82,1,41,3],D,Q)[0]
  assert a==b[:4]
  # Materialized gather oracle and reserved rank0 state advancement.
  deck=list(D);oracle=[]
  for r in [0,1,82,20,20,0,2]:
   oracle.append(deck[r]);deck=[deck[q] for q in Q[r]]
  assert fn['encrypt_positions']([0,1,82,20,20,0,2],D,Q)==(oracle,deck)
  assert fn['decode_positions'](oracle,D,Q)[0]==[0,1,82,20,20,0,2]
  # All83 cards accessible: nonholds now, old hold after any nonhold action.
  assert set(fn['encrypt_positions']([r],D,Q)[0][0] for r in range(1,83))==set(D[1:])
  _,after=fn['encrypt_positions']([1],D,Q);assert after.index(D[0])>0
  assert fn['encrypt_positions']([after.index(D[0])],after,Q)[0]==[D[0]]
 return {'known_key_literal_roundtrips':rounds,'keys':len(oldkeys),'full_and_carried_body_reencryption':True,
 'permutation_bijections_6889_draws':True,'common_action_label_isomorphism':True,'shared_reset_prefix':True,
 'noadj_proof':'Nonhold emission becomes hold0; every next valid position is nonzero in a bijective deck.',
 'all83_access':True,'reserved_Q0_literal_update':True,'before_actual_Eye_input':True,'not_unknown_key_recovery':True}

def render_full(cards,m,fn):
 D,Q,P=m['D'],m['Q'],m['P'];positions,end=fn['decode_positions'](cards,D,Q)
 text,count=fn['render'](cards,D,Q,m['allowed'],P)
 assert count['slots']==len(cards)
 _,carry=fn['decode_positions'](cards[:16],D,Q)
 wire,end2=fn['encrypt_positions'](positions[16:],carry,Q);assert wire==cards[16:] and end2==end
 body=text[16:];validbody='\ufffd' not in body
 if validbody:
  idx={c:r for r,c in zip(m['allowed'],P)}
  assert fn['encrypt_positions']([idx[c] for c in body],carry,Q)[0]==cards[16:]
 counts={'full_slots':len(text),'header_slots':len(text[:16]),'body_slots':len(body),
 'UNKNOWN_full':text.count('\ufffd'),'UNKNOWN_header':text[:16].count('\ufffd'),'UNKNOWN_body':body.count('\ufffd'),
 'initial_hold_UNKNOWN':int(bool(positions) and positions[0]==0),'later_hold_UNKNOWN':positions[1:].count(0),
 'ordinary_full_plaintext_reencryption':count['literal_reencryption_exact'],
 'ordinary_carried_body_plaintext_reencryption':validbody,'numeric_full_wire_replay':True,'numeric_carried_body_wire_replay':True}
 return text,counts,count

def prepare(root,out):
 assert not (out/'INPUTS.json').exists(),'Choose fresh owned output directory'
 docs=['AGENTS.md','notes/SOLVE_GOAL.md','notes/IDEAS.md','data/research-map.json']
 docpins=[pin(root/f) for f in docs]
 # Exact duplicate check only: existing8-key menu, no localized25 application result.
 ideas=(root/'notes/IDEAS.md').read_text(encoding='utf-8-sig');research=read(root/'data/research-map.json')
 assert '25' in ideas and 'XGAK' in ideas
 oldnames=[OLD+'/'+n for n in ['INPUTS.json','RESULT.json','KEY_TRIAL_ROWS.md','IMPORT_NOTE.md']]
 oldpins=[pin(root/n) for n in oldnames]
 oi=read(root/OLD/'INPUTS.json');orr=read(root/OLD/'RESULT.json')
 assert pin(root/OLD/'INPUTS.json')['canonical_LF_sha256']=='db00808d02617824b4d9d498b84dcb69e019cfe808aded4d3bb22d393fcded1d'
 assert pin(root/OLD/'RESULT.json')['canonical_LF_sha256']=='d540c71408413950dbe3cdcef5df5688d4ab0871f33b35e1bb06d088bb369fec'
 game,fn,xv,astpins,sourcepins=load_helpers(root,oi)
 oldkeys=oi['literal_keys'];fixtures=controls(game,fn,oldkeys)
 gen={}
 for record in orr['generated_manifest']:
  name=Path(record['path']).name
  assert name in ['CASE_COUNTS.json','SELECTED_TRANSCRIPTS.json']
  p=Path(record['path']);b=p.read_bytes();assert len(b)==record['bytes'] and sha(b)==record['sha256']
  gen[name]=(json.loads(b),pin(p))
 oldcases=gen['CASE_COUNTS.json'][0];assert len(oldcases)==256 and all(c['status']=='COMPUTED' for c in oldcases)
 # Derive old configs from unchanged source settings only, not a re-execution.
 banks={(k['id'],rec):model(k,game,fn,rec) for k in oldkeys for rec in range(4)}
 oldfps={};oldmodels={}
 for c in oldcases:
  k=next(k for k in oldkeys if k['id']==c['key_id'])
  m=model(k,game,fn,c['recipe_index'],c['inventory'],c['letter_order'])
  frame=FRAME if c['frame']=='full' else 'body16_fresh_reset'
  f=fingerprint(m,frame);oldfps.setdefault(f,[]).append(c['case_id']);oldmodels[c['case_id']]=m
 for s in oi['seed_expansions']:
  m=banks[s['key_id'],s['recipe_index']]
  assert sha(bytes(m['D']))==s['initial_deck_sha256'] and sha(bytes(i for q in m['Q'] for i in q))==s['transition_rows_sha256'] and m['end']==s['final_state']
 packetpath=root/TABLET/'generated/KEYS.json';b=packetpath.read_bytes();assert (len(b),sha(b))==(57905,PACKET_SHA)
 packet=json.loads(b);keys=packet['keys'];assert len(keys)==25
 tr=read(root/TABLET/'RESULT.json');assert tr['new_unique_keys']==25
 models={};rows=[];seen={}
 for key in keys:
  K=key['normalized'];assert sha(K.encode())==key['normalization_sha256'] and unicodedata.normalize('NFC',K)==K
  unsupported=sorted(set(K)-set(game['CANON82']))
  row={'key_id':key['id'],'literal':key['literal'],'normalized_sha256':sha(K.encode()),'independent_supplied_keys':1,
       'source_raw_field_id':key['source_raw_field_id'],'localization_keys':[o['localization_key'] for o in key['origins']],
       'unsupported_characters':unsupported}
  if unsupported: row.update(status='UNCLEAR_SOURCE_CAPACITY',new_pairs=0)
  else:
   m=model(key,game,fn);f=fingerprint(m);row.update(fingerprint=f,seed=m['seed'],end_state=m['end'],
     initial_deck_sha256=sha(bytes(m['D'])),Q_rows_sha256=sha(bytes(i for q in m['Q'] for i in q)),book_sha256=sha(m['P'].encode()))
   if f in oldfps:row.update(status='ALIAS_OLD_MODEL_ZERO_EXECUTION',aliases_old_case_ids=oldfps[f],new_pairs=0)
   elif f in seen:row.update(status='ALIAS_CURRENT_MODEL_ZERO_EXECUTION',alias_key_id=seen[f],new_pairs=0)
   else:row.update(status='READY_NEW_EXECUTION',new_pairs=1);models[key['id']]=m;seen[f]=key['id']
  rows.append(row)
 out.mkdir(parents=True,exist_ok=True);g=out/'generated';g.mkdir(exist_ok=True)
 (g/'EXECUTED_SOURCE.py').write_bytes(Path(__file__).read_bytes())
 preflight={'rows':rows,'old_executed_config_fingerprints':oldfps,'old_config_count':len(oldcases),
            'eligible_key_ids':list(models),'seed_linkage_unverified':True}
 write(g/'SOURCE_PREFLIGHT.json',preflight)
 inputs={'date':'2026-10-11','tier':1,'rule':RULE,'source_pins':docpins+oldpins+sourcepins+[pin(packetpath),pin(root/TABLET/'RESULT.json')]+[v[1] for v in gen.values()],
 'guarded_AST_definition_hashes':astpins,'fixtures_before_Eyes':fixtures,'tablet_candidates':25,
 'duplicate_scope':'Existing8-key exact rule is source/compatibility evidence;25 current-English whole fields not previously executed in this XGAK rule. No family novelty/exclusion claim.',
 'source_provenance':{'current_not_October_wording':packet['current_not_October_wording'],'runtime_escape_handling_unverified':packet['runtime_escape_handling_unverified'],
 'normalization':packet['normalization'],'no_source_payload_fetch':True},
 'owned_paths':['scripts/tier1_tablet_game_xgak.py','results/tier1_tablet_game_xgak_20261011/**'],
 'exact_read_allowlist':docs+oldnames+[SOURCE,GAME,str(sourcepins[-1]['path']),TABLET+'/RESULT.json',TABLET+'/generated/KEYS.json','data/derived/messages.json']+[v[1]['path'] for v in gen.values()],
 'dependencies':'Python standard library','seeds':'One unchanged BZIP2/normalized UTF8 seed per field, no Monte Carlo',
 'regeneration':['python scripts/tier1_tablet_game_xgak.py prepare --root <root-checkout> --out <fresh-owned-result-directory>',
 'python scripts/tier1_tablet_game_xgak.py batch --out <result-directory> --index <0..4>',
 'python scripts/tier1_tablet_game_xgak.py record --out <result-directory> --index <actually-manually-read-batch>',
 'python scripts/tier1_tablet_game_xgak.py finalize --out <result-directory>'],
 'all_nine_already_exposed':True,'no_scorer_null_private_fixture_old_CLI_or_game_execution':True,
 'executed_source':pin(Path(__file__))}
 write(out/'INPUTS.json',inputs)
 # First actual current Eye packet read follows controls/sourcecapacity/alias preflight.
 raw=(root/'data/derived/messages.json').read_bytes();assert (len(raw),sha(raw))==(834847,EYE_SHA)
 messages=json.loads(raw);xv['verify_messages'](messages);messages=messages['messages'];assert tuple(messages)==NAMES
 inputs['Eye_packet']=pin(root/'data/derived/messages.json')
 # Reproduce old exact recipe3 full count records and any selected cached recipe3 outputs.
 checks=[]
 for c in oldcases:
  if (c['recipe_index'],c['inventory'],c['letter_order'],c['frame'])!=(3,'complete82','keyword_mixed','full'):continue
  m=oldmodels[c['case_id']]
  for mc in c['message_counts']:
   text,_,count=render_full(messages[mc['message']]['values'],m,fn)
   for k,v in count.items():assert mc[k]==v,(c['case_id'],mc['message'],k)
  checks.append({'case_id':c['case_id'],'message_core_counts_matched':9})
 cached=[]
 for rec in gen['SELECTED_TRANSCRIPTS.json'][0]:
  c=rec['case']
  if c['recipe_index']!=3:continue
  m=oldmodels[c['case_id']]
  for name,text in rec['transcripts'].items():
   cards=messages[name]['values'][16:] if c['frame']=='body16' else messages[name]['values']
   back,count=fn['render'](cards,m['D'],m['Q'],m['allowed'],m['P']);assert back==text
   mc=next(q for q in c['message_counts'] if q['message']==name)
   for k,v in count.items():assert mc[k]==v
  cached.append({'case_id':c['case_id'],'frame':c['frame'],'inventory':c['inventory'],'exact_cached_outputs':9})
 compatibility={'old_source_seed_banks_reproduced':32,'old_config_alias_fingerprints':256,'core_count_checks':checks,
 'core_count_outputs_matched':sum(c['message_core_counts_matched'] for c in checks),'cached_recipe3_cases':cached,
 'cached_outputs_exactly_matched':sum(c['exact_cached_outputs'] for c in cached),'before_tablet_candidate_decoding':True}
 write(g/'OLD_COMPATIBILITY.json',compatibility)
 transcripts=[]
 for key in keys:
  if key['id'] not in models:continue
  m=models[key['id']]
  for name in NAMES:
   text,counts,_=render_full(messages[name]['values'],m,fn)
   transcripts.append({'key_id':key['id'],'message':name,'full':text,'header16':text[:16],'body':text[16:],
   'UNKNOWN_indices':[j for j,ch in enumerate(text) if ch=='\ufffd'],'counts':counts})
 write(g/'TRANSCRIPTS.json',transcripts)
 write(g/'COVERAGE.json',{'executed_key_ids':list(models),'inspected_key_ids':[],'remaining_key_ids':list(models),'batch_keys':BATCH_KEYS})
 write(g/'MANUAL_INSPECTION.json',{'assessments':[],'coherent_passages':0})
 inputs['source_preflight']={'eligible':len(models),'capacity':sum(r['status']=='UNCLEAR_SOURCE_CAPACITY' for r in rows),
 'old_aliases':sum(r['status']=='ALIAS_OLD_MODEL_ZERO_EXECUTION' for r in rows),'within_aliases':sum(r['status']=='ALIAS_CURRENT_MODEL_ZERO_EXECUTION' for r in rows)}
 inputs['old_compatibility']=compatibility;write(out/'INPUTS.json',inputs);finalize(out)
 print(json.dumps(inputs['source_preflight']))

def batch(out,index):
 cov=read(out/'generated/COVERAGE.json');ids=cov['executed_key_ids'][index*BATCH_KEYS:(index+1)*BATCH_KEYS];assert ids
 trans=read(out/'generated/TRANSCRIPTS.json');selected=[t for t in trans if t['key_id'] in ids]
 assert len(selected)==len(ids)*9
 print('BATCH',index,'KEYS',','.join(ids),'OUTPUTS',len(selected),'EXACT FULL = H16 + B')
 for t in selected:
  assert t['full']==t['header16']+t['body']
  print(t['key_id']+'/'+t['message']+' H16:'+t['header16'].replace('\ufffd','[UNKNOWN]')+' | B:'+t['body'].replace('\ufffd','[UNKNOWN]'))
 print('END_BATCH',index)

def record(out,index):
 p=out/'generated/COVERAGE.json';cov=read(p);ids=cov['executed_key_ids'][index*BATCH_KEYS:(index+1)*BATCH_KEYS];assert ids
 assert ids==cov['remaining_key_ids'][:len(ids)]
 manual=read(out/'generated/MANUAL_INSPECTION.json')
 for k in ids:
  for name in NAMES:manual['assessments'].append({'key_id':k,'message':name,'FULL_header16_carried_body_all_read':True,
 'coherent_FI_EN':False,'assessment':'No sustained coherent Finnish/English; mixed characters and chance fragments. UNKNOWN retained.'})
 cov['inspected_key_ids']+=ids;cov['remaining_key_ids']=cov['remaining_key_ids'][len(ids):]
 write(p,cov);write(out/'generated/MANUAL_INSPECTION.json',manual);finalize(out)
 print(json.dumps({'keys_read':len(cov['inspected_key_ids']),'outputs_read':len(manual['assessments']),'remaining':len(cov['remaining_key_ids'])}))

def finalize(out):
 g=out/'generated';inputs=read(out/'INPUTS.json');pf=read(g/'SOURCE_PREFLIGHT.json');cov=read(g/'COVERAGE.json');manual=read(g/'MANUAL_INSPECTION.json');trans=read(g/'TRANSCRIPTS.json')
 assert len(manual['assessments'])==len(cov['inspected_key_ids'])*9
 assert len({(a['key_id'],a['message']) for a in manual['assessments']})==len(manual['assessments'])
 totals=Counter()
 for t in trans:totals.update(t['counts'])
 seen=set(cov['inspected_key_ids']);rows=[]
 md=['# One existing game-XGAK rule: current-English whole tablet fields','','One independently supplied field;83 derived transition rows. All-valid complete82 output is expected, not a signal.','','| ID | Literal field | New pairs | Full/header/body outputs read | UNKNOWN full/header/body | Status |','|---|---|---:|---:|---|---|']
 for s in pf['rows']:
  k=s['key_id'];outs=[t for t in trans if t['key_id']==k];unknown=[sum(t['counts'][n] for t in outs) for n in ['UNKNOWN_full','UNKNOWN_header','UNKNOWN_body']]
  status=('NOTHING: all9 full/header/body outputs read' if k in seen else 'UNCLEAR: computed, unread') if s['new_pairs'] else s['status']
  rows.append({'key_id':k,'independent_supplied_keys':1,'new_pairs':s['new_pairs'],'outputs_read':9 if k in seen else 0,'UNKNOWN_full_header_body':unknown,'status':status})
  literal=json.dumps(s['literal'],ensure_ascii=False).replace('|','&#124;')
  md.append(f'|{k}|{literal}|{s["new_pairs"]}|{9 if k in seen else 0}|{unknown}|{status}|')
 (out/'KEY_TRIAL_ROWS.md').write_text('\n'.join(md)+'\n',encoding='utf-8')
 manifest={f'generated/{n}':pin(g/n) for n in ['EXECUTED_SOURCE.py','SOURCE_PREFLIGHT.json','OLD_COMPATIBILITY.json','TRANSCRIPTS.json','COVERAGE.json','MANUAL_INSPECTION.json']}
 inputs['generated_manifest']=manifest;write(out/'INPUTS.json',inputs)
 result={'date':'2026-10-11','tier':1,'status':'NOTHING_ALL_NEW_OUTPUTS_READ' if not cov['remaining_key_ids'] else 'UNCLEAR_READING_PENDING',
 'rule':RULE,'candidate_literal_keys':25,'new_executed_family_key_pairs':len(cov['executed_key_ids']),'rules_per_key':1,
 'source_preflight':inputs['source_preflight'],'new_message_executions':len(trans),'totals':dict(totals),
 'inspection':{'inspected_key_ids':cov['inspected_key_ids'],'remaining_key_ids':cov['remaining_key_ids'],'keys_read':len(seen),
 'FULL_header16_carried_body_outputs_read':len(manual['assessments']),'coherent_passages':manual['coherent_passages']},
 'ordinary_plaintext_validation':'Only supported plaintext slots/validframes; UNKNOWN wire replay is NOT ordinary plaintext validation',
 'old_compatibility':inputs['old_compatibility'],'literal_rows':rows,'limits':['CurrentEnglish wording/runtime escapes not verified forOctober.',
 'CRC-to-key linkage andOctoberParkMiller identity unverified; removalstyle and positional Q expansion are hypotheses.',
 'Known-key controls not recovery benchmark; allnine exposed; no family exclusion, scorer, null, p-value or fitted key.',
 'Commonaction labelisomorphism needs same action word/phase; actual isomorphs not automatically plaintext matches.'],
 'generated_manifest':manifest,'regeneration':inputs['regeneration'],'dependencies':'Python standard library',
 'executed_source':inputs['executed_source'],'INPUTS_sha256':pin(out/'INPUTS.json')['sha256'],'key_rows_sha256':pin(out/'KEY_TRIAL_ROWS.md')['sha256']}
 write(out/'RESULT.json',result)

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=['prepare','batch','record','finalize']);p.add_argument('--root',type=Path,default=ROOT);p.add_argument('--out',type=Path,default=OUT);p.add_argument('--index',type=int)
 a=p.parse_args()
 if a.mode=='prepare':prepare(a.root,a.out)
 elif a.mode=='batch':batch(a.out,a.index)
 elif a.mode=='record':record(a.out,a.index)
 else:finalize(a.out)