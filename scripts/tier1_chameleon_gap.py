"""One fixed Soft-Chameleon82 / keyword-conjugate nonzero-gap83 adaptation.

Only own code executes. --stage prepare validates controls before Eye access.
Read each key with --stage read --key K0001; mark only after actual inspection.
No scores, nulls, key fitting, alternate header clocks, or recipe menus.
"""
from __future__ import annotations
import argparse
import ast
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
from string import ascii_letters, digits
import unicodedata

OUT='results/tier1_chameleon_gap_20261011'
HELPER='scripts/tier1_keyword_autokey.py'
HELPER_SHA='67d838c37ec81dbc1e86c01e87e97c9c311d3eaa3131d3b908954d20768e5817'
PACKET='results/tier1_keyword_autokey_20261010/generated/KEYS.json'
PACKET_SHA='40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835'
HUTTON='scripts/tier1_hutton_gap.py'
HUTTON_SHA='e25a8f4120c8ef7ba3f6c9a260dd4f7e7b63fcb36e8bb5d8a1ff14d35fb7e63e'
EYE='data/derived/messages.json'
EYE_SHA='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
PRIOR='results/tier1_rc4_hold_deck_20261011'
READS=['AGENTS.md','notes/SOLVE_GOAL.md','notes/IDEAS.md','data/research-map.json',
 'scripts/tier1_rc4_hold_deck.py',PRIOR+'/INPUTS.json',PRIOR+'/RESULT.json',HELPER,PACKET,HUTTON]
STARTERS=['LUMIKKI','KOLMISILM\u00c4','NOITA','SAMPO','KALEVALA','V\u00c4IN\u00c4M\u00d6INEN','ILMARINEN','LOUHI']
P=''.join(sorted(set(' '+ascii_letters+digits+'\u00c5\u00c4\u00d6\u00e5\u00e4\u00f6'+'. ,:;!?\'-"()/='.replace('. ','.'))))
assert len(P)==len(set(P))==82
SOURCE={
 'primary_url':'https://dspacemainprd01.lib.uwaterloo.ca/server/api/core/bitstreams/8ee7e09a-6d9a-412b-bcea-1a01fbdf54ca/content',
 'author':'Matthew McKague','publication_year':2005,'section':'4.2; Figures4.1-4.2',
 'acquisition':'Parent read primary text; no additional network fetch or downloaded source execution by this helper.',
 'algorithm_receipt':'The parent supplied and confirmed the shuffle, J-cycle, advance/double-S/swap and separate-zero body clock conventions.',
 'verification_limit':'No primary published test vector is claimed; figure screenshots were not available to parent. Independent own-code fixtures validate the stated recipe, not source authorship.'}
METHOD={
 'family':'Soft-Chameleon double mutable-S substitution at N82, adapted to keyword-conjugate nonzero gap83 channel',
 'independent_keys':1,'one_rule_per_word':True,'P82':'Fixed Unicode-sorted complete82; never keyword mixed',
 'key':'Existing NFC-uppercase-NFC whitespace collapse, then UTF8 bytes; one supplied word derives A,J,D',
 'shuffle':'j_local=0; for i=0..81: j_local=(j_local+i+key[i%L])%82; swap S[i],S[j_local]. Every pass has its own local j.',
 'A_J':'Shuffle identity82 with keyword bytes to A; define J[A[i]]=A[(i+1)%82]',
 'D_R':'Existing numeric_mixed83 keyword helper, with inverse R; no relabel fitting',
 'IV':'Exactly observed first16 labels are metadata; IV[i]=R(c[i])%82. Copy S=A and shuffle once with those16 IV integers, resetting local shuffle accumulator0.',
 'body_clock':'Independent j_body=0 after IV pass. Advance j_body=J[j_body] before each inner event.',
 'inner_encode':'t=S[p]; q=S[t]; swap S[t],S[j_body] after substitution; p and q in0..81',
 'inner_decode':'t=inverseS[q]; p=inverseS[t]; same swap after inversion',
 'carrier':'prev=c15; c=D[(R(prev)+1+q)%83]. Decode d=(R(c)-R(prev))%83; q=d-1.',
 'invalid':'Gap d0 is explicit INVALID; halt immediately with unprocessed later body slots STATE_UNKNOWN. No fabricated state update or skipped slot.',
 'frame':'Canonical full forward labels only. Header c0..c15 copied literal metadata, not plaintext. Body c16 onward only; reset A,J,D and body clock per original message.',
 'isomorphism':'Same inner entry S,J,j and same plaintext phase give corresponding R-conjugate outer translations. Different actual IV headers can change S; no universal actual-header/label-isomorphism claim.',
 'inspection':'All8x9 metadata headers and complete bodies; no score selection or branch choice.',
 'success':'Sustained coherent Finnish/English plus ordinary body re-encryption and exact literal header framing; printable validity or isolated words is not SIGNAL.',
 'scope':'Our inventory82/carrier83/header-IV conversion are adaptations, not authenticated Noita laws. No flatness/mod101, solver exclusion or blindness claim; all nine already exposed.'}

def sha(b):return hashlib.sha256(b).hexdigest()
def pin(p):
 b=p.read_bytes();return {'bytes':len(b),'sha256':sha(b),'canonical_LF_sha256':sha(b.replace(b'\r\n',b'\n'))}
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,x):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
def guarded(root):
 b=(root/HELPER).read_bytes();assert sha(b.replace(b'\r\n',b'\n'))==HELPER_SHA
 tree=ast.parse(b.decode('utf-8-sig'));wanted={'normalize','alphabet','invert'}
 nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in wanted]
 assert {n.name for n in nodes}==wanted
 env={'unicodedata':unicodedata};exec(compile(ast.Module(body=nodes,type_ignores=[]),HELPER+'::pure-only','exec'),env)
 return env,{'definitions':sorted(wanted),'AST_sha256':{n.name:sha(ast.dump(n).encode()) for n in nodes},'whole_module_executed':False,'transitive_reads':False}
def shuffle(S,key):
 assert key;j=0;n=len(S);S=S[:]
 for i in range(n):
  j=(j+i+key[i%len(key)])%n;S[i],S[j]=S[j],S[i]
 return S

def make(word,h):
 K=list(word.encode('utf-8'));A=shuffle(list(range(82)),K);J=[0]*82
 for i,x in enumerate(A):J[x]=A[(i+1)%82]
 D=h['alphabet'](word,'numeric_mixed');R=h['invert'](D)
 return {'word':word,'K':K,'A':A,'J':J,'D':D,'R':R}
def init(model,header):
 assert len(header)==16 and all(0<=x<=82 for x in header)
 IV=[model['R'][x]%82 for x in header]
 return {'S':shuffle(model['A'],IV),'j':0},IV

def copy(st):return {'S':st['S'][:],'j':st['j']}
def step_encode(p,st,J):
 S=st['S'];st['j']=J[st['j']];t=S[p];q=S[t]
 S[t],S[st['j']]=S[st['j']],S[t]
 return q

def step_decode(q,st,J):
 S=st['S'];st['j']=J[st['j']];t=S.index(q);p=S.index(t)
 S[t],S[st['j']]=S[st['j']],S[t]
 return p

def encode_indices(indices,model,header):
 st,IV=init(model,header);wire=header[:];prev=header[-1];qs=[]
 for p in indices:
  assert 0<=p<82;q=step_encode(p,st,model['J']);qs.append(q)
  prev=model['D'][(model['R'][prev]+1+q)%83];wire.append(prev)
 return {'wire':wire,'final':st,'qs':qs,'IV':IV}
def encode_text(text,model,header):return encode_indices([P.index(c) for c in text],model,header)
def decode(wire,model):
 assert len(wire)>=16;header=wire[:16];st,IV=init(model,header);prev=header[-1]
 plain=[];indices=[];qs=[];invalid_at=None
 for pos,c in enumerate(wire[16:]):
  if invalid_at is not None:plain.append(None);indices.append(None);qs.append(None);continue
  d=(model['R'][c]-model['R'][prev])%83
  if not d:invalid_at=pos;plain.append(None);indices.append(None);qs.append(None);continue
  q=d-1;p=step_decode(q,st,model['J']);qs.append(q);indices.append(p);plain.append(P[p]);prev=c
 return {'metadata_header16':header,'IV16':IV,'body':plain,'indices':indices,'qs':qs,'invalid_at_body_index':invalid_at,'final':st}

# Independent paired-card oracle: scans domain/value pairs rather than mutable S indexing.
def oracle(p,cards,cycle,clock):
 n=len(cards);next_clock=cycle[(cycle.index(clock)+1)%n]
 t=next(value for domain,value in cards if domain==p)
 q=next(value for domain,value in cards if domain==t)
 vt=next(value for domain,value in cards if domain==t)
 vj=next(value for domain,value in cards if domain==next_clock)
 after=[(domain,vj if domain==t else vt if domain==next_clock else value) for domain,value in cards]
 return q,after,next_clock

def fixtures(models):
 checks=Counter();detail=[]
 for n in range(2,6):
  for values in itertools.permutations(range(n)):
   for cycle in [list(range(n)),list(reversed(range(n)))]:
    J=[cycle[(cycle.index(i)+1)%n] for i in range(n)]
    for j in range(n):
     for p in range(n):
      st={'S':list(values),'j':j};ds=copy(st)
      q,after,clock=oracle(p,list(enumerate(values)),cycle,j)
      assert step_encode(p,st,J)==q and st=={'S':[v for _,v in after],'j':clock}
      assert step_decode(q,ds,J)==p and ds==st
      checks['independent_tiny_paired_card_choices']+=1
 for model in models:
  for k in range(82):
   header=[(i*7+k)%83 for i in range(16)];st,iv=init(model,header)
   assert len(iv)==16 and st['j']==0 and sorted(st['S'])==list(range(82))
   for p in range(82):
    a=copy(st);b=copy(st);q=step_encode(p,a,model['J'])
    assert step_decode(q,b,model['J'])==p and a==b and sorted(a['S'])==list(range(82))
    checks['all82_one_step_inverse_mutable_permutation_choices']+=1
  texts=['','A','HELLO WORLD','SUOMI JA KALEVALA','V\u00c4IN\u00c4M\u00d6INEN LAULAA.','A B A','\u00c5\u00c4\u00d6\u00e5\u00e4\u00f6','The quick fox 0123!?','A'*85]
  for text in texts:
   header=[(13*i+len(text))%83 for i in range(16)]
   enc=encode_text(text,model,header);dec=decode(enc['wire'],model)
   assert dec['body']==list(text) and dec['final']==enc['final']
   assert encode_text(''.join(dec['body']),model,header)['wire']==enc['wire']
   assert encode_text(text,model,header)==enc # reset
   assert enc['wire'][:16]==header and len(enc['wire'])==16+len(text)
   assert all(a!=b for a,b in zip(enc['wire'][15:],enc['wire'][16:]))
   checks['known_FI_EN_empty_odd_reset_header16_ordinary_roundtrip']+=1
  # All83 output labels under fixed entry: first step reaches82 except seed;
  # a second ordinary step returns seed. Construct desired q via two inverses.
  header=[0]*16;st,_=init(model,header);reachable=set()
  for p in range(82):reachable.add(encode_indices([p],model,header)['wire'][-1])
  p0=st['S'].index(st['S'].index(0));q0=step_encode(p0,st,model['J']);assert q0==0
  p1=st['S'].index(st['S'].index(81));assert step_encode(p1,st,model['J'])==81
  aba=encode_indices([p0,p1],model,header)['wire'];assert aba[-3]==aba[-1] and aba[-2]!=aba[-1]
  reachable.add(aba[-1]);assert reachable==set(range(83));checks['ABA_all83_reach_noadj']+=1
  # Conditional outer translation with exactly matching inner entry/phase.
  entry,_=init(model,header)
  for rseed in range(83):
   st=copy(entry);r=rseed;gaps=[]
   for p in [0,1,2,81,5,0]:q=step_encode(p,st,model['J']);r=(r+1+q)%83;gaps.append((r-rseed)%83)
   if rseed==0:baseline=gaps
   assert gaps==baseline;checks['conditional_outer_translation_same_inner_entry']+=1
  bad=header+[header[-1],1,2];dec=decode(bad,model)
  assert dec['invalid_at_body_index']==0 and dec['body']==[None]*3 and dec['final']==entry
  checks['invalid_gap_halt_tail_unknown_no_state_fabrication']+=1
  # The independently shuffled IV must change the entry for this contrasting header.
  other,_=init(model,list(range(16)));assert other['S']!=entry['S'];checks['header_IV_changes_state_not_universal_isomorphism']+=1
 detail.append({'checks':dict(checks),'pass':True,'no_published_test_vector_claim':True})
 return {'pass':True,'checks':dict(checks),'detail':detail}

def manifest(out):
 return {p.relative_to(out).as_posix():pin(p) for p in sorted((out/'generated').iterdir()) if p.is_file()}
def verify_snapshot(out):
 original=(out/'generated/EXECUTED_SOURCE.py').read_bytes();current=Path(__file__).read_bytes()
 assert original==current,'Source changed after preparation; do not run changed recipe.'
 return pin(Path(__file__))
def prepare(root,out):
 assert not (out/'INPUTS.json').exists(),'Use a fresh output directory.'
 h,astpin=guarded(root);b=(root/PACKET).read_bytes();assert sha(b)==PACKET_SHA
 packet=json.loads(b);keys=packet['keys'][:8]
 assert [k['normalized'] for k in keys]==STARTERS and all(h['normalize'](k['literal'])==k['normalized'] for k in keys)
 hb=(root/HUTTON).read_bytes();assert len(hb)==12428 and sha(hb.replace(b'\r\n',b'\n'))==HUTTON_SHA
 # Read only P assignment, no Hutton imports/routines/CLI.
 tree=ast.parse(hb.decode('utf-8-sig'));node=next(n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='P' for t in n.targets))
 assert ast.get_source_segment(hb.decode('utf-8-sig'),node)=="P = ''.join(sorted(set(' ' + ascii_letters + digits + '\\u00c5\\u00c4\\u00d6\\u00e5\\u00e4\\u00f6' + '.,:;!?\\'-\"()/=')))"
 models=[make(k['normalized'],h) for k in keys]
 tuples=[sha(json.dumps({x:m[x] for x in ['A','J','D']},sort_keys=True).encode()) for m in models]
 assert len(set(tuples))==8
 prior=load(root/(PRIOR+'/RESULT.json'));assert prior['method']['event'].startswith('t begins0.')
 controls=fixtures(models);assert controls['pass']
 out.mkdir(parents=True,exist_ok=True);(out/'generated').mkdir(exist_ok=True)
 (out/'generated/EXECUTED_SOURCE.py').write_bytes(Path(__file__).read_bytes())
 save(out/'generated/FIXTURES.json',controls)
 save(out/'generated/MODELS.json',[dict(id=k['id'],literal=k['literal'],**m,tuple_sha256=t) for k,m,t in zip(keys,models,tuples)])
 inputs={'schema':'tier1-chameleon-gap-protocol-v1','date':'2026-10-11','phase':'PRE_EYE_CONTROLS_PASSED','Eye_input_accessed':False,
  'owned_paths':['scripts/tier1_chameleon_gap.py',OUT+'/**'],'method':METHOD,'primary_source':SOURCE,'inventory82':P,
  'exact_root_read_allowlist':READS+[EYE],'read_pins':{x:pin(root/x) for x in READS},'guarded_helpers':astpin,
  'inventory_source_assignment_only':ast.get_source_segment(hb.decode('utf-8-sig'),node),
  'packet_scope':'First8 entries only; no later game/tablet/corpus key used. Packet raw hash pinned, later entries not used as keys.',
  'keys':[{'id':k['id'],'literal':k['literal'],'normalized':k['normalized'],'UTF8_hex':k['normalized'].encode().hex(),'tuple_sha256':t} for k,t in zip(keys,tuples)],
  'duplicates':{'exact_prior_test_found':False,'RC4_distinction':'Prior83 held deck is single rank emission with index-only nonhold shuffle; this82 mutating S-box uses two substitutions and swaps indexed by intermediate t/body J clock, then independent gap carrier.','within8_tuple_aliases':0},
  'controls':controls,'executed_source':pin(Path(__file__)),'dependencies':['Python3 standard library'],'seeds':None,
  'expected_eye_sha256':EYE_SHA,'blindness':'All nine already exposed; no blind validation claimed.'}
 save(out/'INPUTS.json',inputs)
 (out/'SOURCE_REGEN.md').write_text('# Source and regeneration\n\nOne fixed eight-word Soft-Chameleon82/gap83 adaptation;1 independent word per row. The primary thesis section4.2 is parent-supplied algorithm provenance, not a fetched code dependency or Noita source. Fixed inventory from the pinned Hutton P assignment only. Each shuffle local accumulator and the separate body clock start at0. The16-label nonce is literal metadata, not plaintext.\n\nUse Python3 standard library from any checkout containing the exact pinned own helper/data files:\n\n```\npython -X utf8 scripts/tier1_chameleon_gap.py --root . --out <fresh-output-directory> --stage prepare\npython -X utf8 scripts/tier1_chameleon_gap.py --root . --out <same-output-directory> --stage run\npython -X utf8 scripts/tier1_chameleon_gap.py --root . --out <same-output-directory> --stage read --key K0001\npython -X utf8 scripts/tier1_chameleon_gap.py --root . --out <same-output-directory> --stage mark --key K0001\npython -X utf8 scripts/tier1_chameleon_gap.py --root . --out <same-output-directory> --stage finalize\n```\n\nRepeat read/mark for K0002 through K0008 only after inspecting every displayed metadata header and complete body. Marking is human inspection credit, not automatic regeneration. If coherent text occurs, stop and notify before promotion. No source edits after prepare; the exact executed snapshot is checked in all later stages.\n\nRaw and canonical-LF SHA-256 pins are separate. Canonical-LF here replaces CRLF with LF only, retaining BOM/lone-CR bytes; no source rewrite. `RESULT.generated_manifest` pins each ignored artifact including snapshot, models, controls, transcripts, counts and reading record. Candidate bodies remain in ignored generated only. This recipe has no random seed, alternate IV/alphabet/clock, scoring or nulls.\n',encoding='utf-8',newline='\n')
 print(json.dumps({'phase':inputs['phase'],'controls':controls['checks'],'source':inputs['executed_source'],'distinct_tuples':8,'Eye_accessed':False}))

def run(root,out):
 verify_snapshot(out);inputs=load(out/'INPUTS.json');assert inputs['phase']=='PRE_EYE_CONTROLS_PASSED'
 assert not (out/'generated/TRANSCRIPTS.json').exists(),'Candidate run once only.'
 b=(root/EYE).read_bytes();assert sha(b)==EYE_SHA;dat=json.loads(b)
 expected_names=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
 assert isinstance(dat,dict) and isinstance(dat.get('messages'),dict)
 assert list(dat['messages'])==expected_names,'Reject unexpected source message order/schema'
 names=expected_names;messages=[dat['messages'][name] for name in names]
 assert all(isinstance(m,dict) and isinstance(m.get('values'),list) for m in messages)
 wires=[m['values'] for m in messages]
 assert [len(w) for w in wires]==[99,103,118,102,137,124,119,120,114]
 assert set(itertools.chain.from_iterable(wires))==set(range(83))
 assert all(type(c) is int for w in wires for c in w)
 models=load(out/'generated/MODELS.json');rows=[];counts=[]
 for m in models:
  ck=Counter();outs=[]
  for name,w in zip(names,wires):
   dec=decode(w,m);unknown=sum(c is None for c in dec['body']);valid=not unknown
   ck.update(frames=1,metadata_header_slots=16,body_slots=len(dec['body']),invalid_gap_events=int(dec['invalid_at_body_index'] is not None),UNKNOWN_body=unknown,valid_body=int(valid),literal_header_checks=1)
   wire_check=False;ordinary=False
   if valid:
    check=encode_indices(dec['indices'],m,w[:16]);wire_check=check['wire']==w and check['final']==dec['final'];assert wire_check
    text=''.join(dec['body']);ordinary_result=encode_text(text,m,w[:16]);ordinary=ordinary_result['wire']==w and ordinary_result['final']==dec['final'];assert ordinary
    ck.update(numerical_body_reencryptions=1,ordinary_from_text_body_reencryptions=1)
   assert dec['metadata_header16']==w[:16]
   outs.append({'message':name,'metadata_header16':w[:16],'public_IV16':dec['IV16'],'body':dec['body'],'body_rendered':render(dec['body']),
    'invalid_at_body_index':dec['invalid_at_body_index'],'body_numerical_reencryption':wire_check,'body_ordinary_from_text_reencryption':ordinary,'literal_header_framing_check':True})
  rows.append({'key_id':m['id'],'word':m['word'],'tuple_sha256':m['tuple_sha256'],'outputs':outs});counts.append({'key_id':m['id'],'counts':dict(ck)})
 save(out/'generated/TRANSCRIPTS.json',rows);save(out/'generated/COUNTS.json',counts)
 save(out/'generated/READING.json',{'method':'Actual manual reading of each nine-message set before mark. No scoring/count/search replaces reading.','keys':{}})
 inputs['phase']='CANDIDATES_DECODED_AWAITING_MANUAL_READING';inputs['Eye_input_accessed']=True;inputs['Eye_input_pin']=pin(root/EYE);save(out/'INPUTS.json',inputs)
 print(json.dumps({'frames':72,'keys':8,'counts':dict(sum((Counter(x['counts']) for x in counts),Counter())),'phase':inputs['phase']}))
def render(chars):return ''.join(c if c is not None else '[UNKNOWN]' for c in chars)
def read(out,key):
 verify_snapshot(out);row=next(x for x in load(out/'generated/TRANSCRIPTS.json') if x['key_id']==key)
 print(f"KEY {row['key_id']} {row['word']} - all9 metadata headers and complete bodies")
 for o in row['outputs']:
  print(o['message']+' HEADER_METADATA '+json.dumps(o['metadata_header16']))
  print('BODY '+json.dumps(o['body_rendered'],ensure_ascii=False))
  print('CHECKS '+json.dumps({k:o[k] for k in ['invalid_at_body_index','body_numerical_reencryption','body_ordinary_from_text_reencryption','literal_header_framing_check']}))
def mark(out,key):
 verify_snapshot(out);row=next(x for x in load(out/'generated/TRANSCRIPTS.json') if x['key_id']==key)
 record=load(out/'generated/READING.json');assert key not in record['keys']
 record['keys'][key]={'read_metadata_headers':9,'read_complete_bodies':9,'coherent_passages':0,'finding':'All9 complete bodies with exact punctuation/case/UNKNOWN inspected; no sustained coherent Finnish/English. Isolated accidental fragments are not plaintext.','transcript_row_sha256':sha(json.dumps(row,ensure_ascii=False,sort_keys=True).encode())}
 save(out/'generated/READING.json',record);print(key+' manually read/marked')
def finalize(out):
 source=verify_snapshot(out);inputs=load(out/'INPUTS.json');models=load(out/'generated/MODELS.json');counts=load(out/'generated/COUNTS.json');reading=load(out/'generated/READING.json')
 assert set(reading['keys'])=={m['id'] for m in models}
 totals=dict(sum((Counter(x['counts']) for x in counts),Counter()));result={'schema':'tier1-chameleon-gap-result-v1','date':'2026-10-11','status':'NOTHING','counts':{'candidate_words':8,'distinct_tuples':8,'aliases':0,'new_family_literal_pairs':8,'rules_per_key':1,**totals,'manually_read_bodies':72,'manually_read_metadata_headers':72,'coherent_passages':0},'per_key':counts,'method':METHOD,'primary_source':SOURCE,'executed_source':source,'reading':reading,'limits':['Only eight supplied words under this exact adaptation; not a cipher-family exclusion.','All-valid printable output is automatic with nonzero gaps and is not evidence.','Header is metadata only; no full plaintext or header-language claim.','Changing actual nonce-IV can change inner state; conditional isomorphism does not explain all actual shared headers.','No authenticated October/Noita engine identity or mod101/flatness explanation.','No unknown-key fitting, recovery gate, p-value, null or blinded claim.'],'generated_manifest':manifest(out),'regenerate':{'prepare':'python -X utf8 scripts/tier1_chameleon_gap.py --root . --out <fresh-output-directory> --stage prepare','run':'python -X utf8 scripts/tier1_chameleon_gap.py --root . --out <same-output-directory> --stage run','read_mark':'Read/mark K0001..K0008 individually, only after actual reading; see SOURCE_REGEN.md','finalize':'python -X utf8 scripts/tier1_chameleon_gap.py --root . --out <same-output-directory> --stage finalize'},'dependencies':['Python3 standard library'],'seeds':None}
 lines=['# Soft-Chameleon82/gap83 literal-key rows','', 'One word independently supplies each exact fixed construction. Headers are16 public nonce labels, not plaintext. All body text was read. No scoring/null or additional rule menu.','', '| ID | Literal normalized word | Independent keys | New pairs | Body slots | INVALID / UNKNOWN | Ordinary body checks | Bodies / metadata read | Result |','| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |']
 for m,c in zip(models,counts):
  x=c['counts'];lines.append(f"| {m['id']} | {m['word']} | 1 | 1 | {x['body_slots']} | {x['invalid_gap_events']} / {x['UNKNOWN_body']} | {x.get('ordinary_from_text_body_reencryptions',0)} | 9 / 9 | NOTHING, no coherent FI/EN |")
 (out/'KEY_TRIAL_ROWS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')
 inputs['phase']='FINAL_ALL72_BODIES_MANUALLY_READ';save(out/'INPUTS.json',inputs);save(out/'RESULT.json',result)
 print(json.dumps({'status':result['status'],'counts':result['counts'],'source':source,'generated_artifacts':len(result['generated_manifest'])}))
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,default=Path('.'));ap.add_argument('--out',type=Path,default=Path(OUT));ap.add_argument('--stage',choices=['prepare','run','read','mark','finalize'],required=True);ap.add_argument('--key');a=ap.parse_args();root=a.root.resolve();out=a.out.resolve()
 if a.stage=='prepare':prepare(root,out)
 elif a.stage=='run':run(root,out)
 elif a.stage=='read':assert a.key;read(out,a.key)
 elif a.stage=='mark':assert a.key;mark(out,a.key)
 else:finalize(out)
if __name__=='__main__':main()
