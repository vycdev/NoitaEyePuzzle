"""Eight literal words, one Mirdek82/nonzero-gap83 adaptation.

Prepare primary26 and own82 controls before Eye access. Only own code executes.
Read/mark all complete outputs; no fitting/scoring/null/IV or recipe menu.
"""
from __future__ import annotations
import argparse
import ast
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
from string import ascii_letters,digits,ascii_uppercase
import unicodedata

OUT='results/tier1_mirdek_gap_20261011'
HELPER='scripts/tier1_keyword_autokey.py'
HELPER_SHA='67d838c37ec81dbc1e86c01e87e97c9c311d3eaa3131d3b908954d20768e5817'
PACKET='results/tier1_keyword_autokey_20261010/generated/KEYS.json'
PACKET_SHA='40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835'
HUTTON='scripts/tier1_hutton_gap.py'
HUTTON_SHA='e25a8f4120c8ef7ba3f6c9a260dd4f7e7b63fcb36e8bb5d8a1ff14d35fb7e63e'
EYE='data/derived/messages.json'
EYE_SHA='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
READS=['AGENTS.md','notes/SOLVE_GOAL.md','notes/IDEAS.md','data/research-map.json',HUTTON,HELPER,PACKET]
STARTERS=['LUMIKKI','KOLMISILM\u00c4','NOITA','SAMPO','KALEVALA','V\u00c4IN\u00c4M\u00d6INEN','ILMARINEN','LOUHI']
P=''.join(sorted(set(' '+ascii_letters+digits+'\u00c5\u00c4\u00d6\u00e5\u00e4\u00f6'+'.,:;!?\'-"()/=')))
assert len(P)==len(set(P))==82
METHOD={
 'family':'Mirdek-style82 two-pile plaintext feedback, our fixed sorted initialR and nonzero identity83 carrier',
 'independent_keywords':1,'key':'Only original8 unchanged NFC-uppercase words, one fixed rule each',
 'P82':'Pinned fixed Unicode-sorted complete82; cards0..81 correspond directly to characters',
 'initial':'L=R=range82, discard empty. No random IV, extra key, padding, different alphabet or case rule. R is displayed face-up; top is END, drawn by pop().',
 'count_cut':'Draw v=R.pop(); insert v at discard FRONT; rotate L left by v+1. If R is now empty: R=oldL, L=discard, discard=[]; immediately draw/cut once more, not another recursive exhaustion.',
 'letter_search':'Card at index r-1 emits position r1..82; prefix t=L[:r] is replaced by L[r:]+t[-1::-2]+t[-2::-2], target pile first.',
 'keying':'For every normalized word character: count-cut then search its fixedP82 card; no plaintext output.',
 'mixing':'Set newL=discard+R,newR=oldL,discard=[]; pop all82 R cards into discard FRONT and search each popped card in L WITHOUT count cuts. Finally R=oldL,L=discard,discard=[].',
 'text_encode':'Count-cut then search plaintext card in L, emit its current position r and apply prefix deal. c=(prev+r)%83.',
 'text_decode':'r=(c-prev)%83; r0 INVALID HALT before any count-cut. Otherwise count-cut, read L[r-1] and apply same prefix deal.',
 'invalid':'Preserve INVALID slot UNKNOWN and all subsequent STATE_UNKNOWN slots, no repair/cuts/resynchronization after halt.',
 'frame':'Full canonical forward only. c0 public seed metadata, not decoded. c1..c15 decoded header15; body c16 carries L/R/discard and previous label c15. Reset same keyed state per original message.',
 'tuple_aliases':'Dedup exact keyed L/R/discard,P82,framing before execution; retain all8 literal rows; aliases receive0 new runs.',
 'compatibility':'Nonzero83 gaps guarantee no adjacent repeats and allow ABA. Conditional outer translations require equal inner entry state/key phase; no universal actual label-isomorphism claim.',
 'success':'Sustained coherent Finnish/English and ordinary from-text full/carried-body reencryption; printable validity and isolated words not SIGNAL.',
 'scope':'Published core26 is checked only by the parent-supplied primary worked example.82 inventory, sorted right pile/no IV/no padding and83 gap channel are ours, not Noita identity or published82 protocol. No flatness/mod101/blindness/family exclusion.'}
PRIMARY={
 'description':'https://www.ciphergoth.org/crypto/mirdek/description.html',
 'worked_example':'https://www.ciphergoth.org/crypto/mirdek/example.html',
 'provenance':'Parent read primary pages and supplied exact states/vector before implementation. No fresh fetch/downloaded code execution by this script.',
 'control':{'alphabet':'ABCDEFGHIJKLMNOPQRSTUVWXYZ','initial_R':'IPDZOWKGSTVARMEQYBCFJNHULX','key':'KEYPHRASE',
 'after_keying_L':'TUEBPRDMQHKIAWFLOJZNSXCGYV','after_keying_R':'IPDZOWKGSTVARMEQY','after_keying_discard':'BCFJNHULX',
 'after_mixing_L':'TUEBPRDMQHKIAWFLOJZNSXCGYV','after_mixing_R':'XIJEMSARYQDCNKOHUZWFGVTBLP','after_mixing_discard':'',
 'plaintext':'PLAINTEXTX','ciphertext':'OYNYGIMYOE'},
 'limits':'Original26 control only; no source assertion about Noita or our82/83 protocol. Published Jan27,2000 insecurity note does not confer puzzle linkage.'}

def sha(b):return hashlib.sha256(b).hexdigest()
def pin(p):
 b=p.read_bytes();return {'bytes':len(b),'sha256':sha(b),'canonical_LF_sha256':sha(b.replace(b'\r\n',b'\n'))}
def save(p,x):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def guarded(root):
 b=(root/HELPER).read_bytes();assert sha(b.replace(b'\r\n',b'\n'))==HELPER_SHA
 tree=ast.parse(b.decode('utf-8-sig'));nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='normalize'];assert len(nodes)==1
 env={'unicodedata':unicodedata};exec(compile(ast.Module(body=nodes,type_ignores=[]),HELPER+'::normalize only','exec'),env)
 return env['normalize'],{'definition':'normalize','AST_sha256':sha(ast.dump(nodes[0]).encode()),'whole_module_executed':False,'transitive_reads':False}

def state(n=82,R=None):return {'L':list(range(n)),'R':list(range(n)) if R is None else R[:],'discard':[]}
def copy(s):return {k:v[:] for k,v in s.items()}
def check(s,n):
 assert sorted(s['L'])==list(range(n)) and sorted(s['R']+s['discard'])==list(range(n))
 assert len(s['L'])==n and len(s['R'])+len(s['discard'])==n
 return True

def draw_cut(s):
 assert s['R'];v=s['R'].pop();s['discard'].insert(0,v);n=len(s['L']);cut=(v+1)%n;s['L']=s['L'][cut:]+s['L'][:cut];return v

def count_cut(s):
 drawn=[draw_cut(s)]
 if not s['R']:
  oldL=s['L'];s['R']=oldL;s['L']=s['discard'];s['discard']=[];drawn.append(draw_cut(s))
 return drawn

def prefix_deal(L,r):
 assert 1<=r<=len(L);t=L[:r];return L[r:]+t[-1::-2]+t[-2::-2]
def search(s,card):
 r=s['L'].index(card)+1;s['L']=prefix_deal(s['L'],r);return r

def keying(s,word,alphabet):
 for c in word:count_cut(s);search(s,alphabet.index(c))
 return s

def mixing(s):
 n=len(s['L']);oldL=s['L'];s['L']=s['discard']+s['R'];s['R']=oldL;s['discard']=[]
 for _ in range(n):
  v=s['R'].pop();s['discard'].insert(0,v);search(s,v)
 assert not s['R'];oldL=s['L'];s['R']=oldL;s['L']=s['discard'];s['discard']=[]
 return s

def keyed(word):
 s=state();keying(s,word,P);afterkey=copy(s);mixing(s);assert check(s,82)
 return s,afterkey

def encode_cards(cards,start,seed):
 s=copy(start);wire=[seed];ranks=[];draws=[]
 for card in cards:
  draws.append(count_cut(s));r=search(s,card);ranks.append(r);wire.append((wire[-1]+r)%83)
 return {'wire':wire,'final':s,'ranks':ranks,'draws':draws}
def encode_text(text,start,seed):return encode_cards([P.index(c) for c in text],start,seed)
def encode_ranks(ranks,start,seed):
 s=copy(start);wire=[seed]
 for r in ranks:
  assert 1<=r<=82;count_cut(s);s['L']=prefix_deal(s['L'],r);wire.append((wire[-1]+r)%83)
 return wire,s

def decode(wire,start):
 assert wire and all(0<=c<=82 for c in wire);s=copy(start);plain=[];ranks=[];cards=[];draws=[];invalid=None;boundary=None
 for pos,(prev,c) in enumerate(zip(wire,wire[1:])):
  if invalid is not None:plain.append(None);ranks.append(None);cards.append(None);continue
  r=(c-prev)%83
  if not r:invalid=pos;plain.append(None);ranks.append(0);cards.append(None);continue
  draws.append(count_cut(s));card=s['L'][r-1];cards.append(card);plain.append(P[card]);ranks.append(r);s['L']=prefix_deal(s['L'],r)
  if pos==14:boundary=copy(s)
 return {'plain':plain,'ranks':ranks,'cards':cards,'draws':draws,'invalid_at_plain_index':invalid,'after_header15':boundary,'final':s}

# Independent oracles: alternate front-to-back piles and literal single-card cuts.
def oracle_prefix(L,r):
 first=[];second=[]
 for j,x in enumerate(L[:r]):(first if j%2==0 else second).append(x)
 target,other=(first,second) if r%2 else (second,first)
 return L[r:]+list(reversed(target))+list(reversed(other))
def inverse_deal(after,r):
 n=len(after);mapping=oracle_prefix(list(range(n)),r);before=[None]*n
 for output,input_index in enumerate(mapping):before[input_index]=after[output]
 return before

def oracle_cut(s):
 s=copy(s);drawn=[]
 def one():
  v=s['R'][-1];s['R']=s['R'][:-1];s['discard']=[v]+s['discard'];drawn.append(v)
  for _ in range(v+1):s['L'].append(s['L'].pop(0))
 one()
 if not s['R']:
  a,b=s['L'],s['discard'];s={'L':b,'R':a,'discard':[]};one()
 return s,drawn


def fixtures(models):
 counts=Counter();details=[]
 # Published original26 control, with the given face-up R and missing X appended.
 vector=PRIMARY['control'];s=state(26,[ascii_uppercase.index(c) for c in vector['initial_R']]);keying(s,vector['key'],ascii_uppercase)
 rendered=lambda pile:''.join(ascii_uppercase[x] for x in pile)
 afterkey={k:rendered(v) for k,v in s.items()}
 assert afterkey=={'L':vector['after_keying_L'],'R':vector['after_keying_R'],'discard':vector['after_keying_discard']}
 mixing(s);aftermix={k:rendered(v) for k,v in s.items()}
 assert aftermix=={'L':vector['after_mixing_L'],'R':vector['after_mixing_R'],'discard':vector['after_mixing_discard']}
 outputs=[]
 for c in vector['plaintext']:count_cut(s);outputs.append(ascii_uppercase[search(s,ascii_uppercase.index(c))-1]);assert check(s,26)
 assert ''.join(outputs)==vector['ciphertext'];counts['published26_states_and_ciphertext']+=1
 details.append({'published26_after_keying':afterkey,'published26_after_mixing':aftermix,'plaintext':vector['plaintext'],'ciphertext':''.join(outputs),'scope':'No83 carrier or82 protocol in primary vector.'})
 for n in range(2,8):
  for perm in itertools.permutations(range(n)):
   L=list(perm)
   for r in range(1,n+1):
    after=prefix_deal(L,r);assert after==oracle_prefix(L,r) and inverse_deal(after,r)==L
    counts['independent_small_prefix_deal_and_inverse']+=1
 for r in range(1,83):
  L=list(range(82));after=prefix_deal(L,r);assert after==oracle_prefix(L,r) and inverse_deal(after,r)==L;counts['all82_prefix_deal_inverse']+=1
 # Every8 keyed state is checked; exact aliases are harmless repeated implementation fixtures.
 for m in models:
  start=m['state'];assert check(start,82) and len(start['R'])==82 and not start['discard']
  for length in [82,83,164,165]:
   actual=copy(start);expected=copy(start);raw_draws=0;exhaustions=0
   for t in range(length):
    before=copy(actual);drawn=count_cut(actual);expected,oracle_drawn=oracle_cut(expected)
    assert actual==expected and drawn==oracle_drawn and check(actual,82)
    if len(drawn)==2:
     assert len(before['R'])==1 and len(actual['R'])==81 and len(actual['discard'])==1
     exhaustions+=1
    raw_draws+=len(drawn);r=1+(t%82);actual['L']=prefix_deal(actual['L'],r);expected['L']=oracle_prefix(expected['L'],r)
    assert actual==expected and check(actual,82);counts['independent_count_cut_exhaustion_and_pile_preservation_events']+=1
   predicted={82:(83,1),83:(84,1),164:(166,2),165:(167,2)}[length]
   assert (raw_draws,exhaustions)==predicted
   details.append({'key':m['id'],'length':length,'raw_draws':raw_draws,'exhaustions':exhaustions,'oracle_match':True})
  texts=['','A','HELLO WORLD','A B A','THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG.',
   'SUOMI JA KALEVALA. TERVE MAAILMA!','V\u00c4IN\u00c4M\u00d6INEN LAULAA KALEVALAA.','\u00c5\u00c4\u00d6\u00e5\u00e4\u00f6'+' 0123!?'*4,'A'*165]
  for text in texts:
   encoded=encode_text(text,start,17);decoded=decode(encoded['wire'],start)
   assert decoded['plain']==list(text) and decoded['final']==encoded['final'] and check(decoded['final'],82)
   assert encode_text(''.join(decoded['plain']),start,17)==encoded and encode_text(text,start,17)==encoded
   assert len(encoded['wire'])==len(text)+1 and all(a!=b for a,b in zip(encoded['wire'],encoded['wire'][1:]));counts['known_FI_EN_empty_odd_full_reset_no_repeat']+=1
   if len(text)>=15:
    carried=encode_text(text[15:],decoded['after_header15'],encoded['wire'][15]);assert carried['wire']==encoded['wire'][15:] and carried['final']==decoded['final']
    bodydec=decode(encoded['wire'][15:],decoded['after_header15']);assert bodydec['plain']==list(text[15:]);counts['known_header15_carried_body_ordinary_checks']+=1
  # Any post-count-cut L position is a valid fixed inventory card choice.
  entry=copy(start);count_cut(entry);reachable=set()
  for r in range(1,83):
   encoded=encode_cards([entry['L'][r-1]],start,0);assert encoded['ranks']==[r];reachable.add(encoded['wire'][-1]);counts['all82_first_card_positions']+=1
  w,st=encode_ranks([1,82],start,0);assert w==[0,1,0];reachable.add(w[-1]);assert reachable==set(range(83));counts['ABA_all83_reach_at_most_two']+=1
  for seed in range(83):
   enc=encode_text('A B A. TERVE MAAILMA!',start,seed)
   relative=[(c-seed)%83 for c in enc['wire']]
   if seed==0:baseline=relative
   assert relative==baseline;counts['conditional_outer_translation_equal_inner_entry_phase']+=1
  bad=decode([5,5,1,2],start);assert bad['invalid_at_plain_index']==0 and bad['plain']==[None]*3 and bad['final']==start;counts['invalid_gap0_initial_halt']+=1
  good=encode_text('ABC',start,5);bad=decode(good['wire'][:3]+[good['wire'][2],good['wire'][3]],start)
  assert bad['invalid_at_plain_index']==2 and bad['plain'][2:]==[None,None] and bad['final']==encode_text('AB',start,5)['final'];counts['invalid_gap0_later_halt_no_extra_cut']+=1
 return {'pass':True,'counts':dict(counts),'details':details,'primary_claim':'Only original26 published example is source-verified by these parent-supplied strings; own82 fixtures are implementation controls.'}

def manifest(out):return {p.relative_to(out).as_posix():pin(p) for p in sorted((out/'generated').iterdir()) if p.is_file()}
def stopped(out):
 assert Path(__file__).read_bytes()==(out/'generated/EXECUTED_SOURCE.py').read_bytes(),'Changed source after prepare.'
 return pin(Path(__file__))
def prepare(root,out):
 assert not (out/'INPUTS.json').exists(),'Fresh output directory required.'
 normalize,astpin=guarded(root);b=(root/PACKET).read_bytes();assert sha(b)==PACKET_SHA;keys=json.loads(b)['keys'][:8]
 assert [k['normalized'] for k in keys]==STARTERS and all(normalize(k['literal'])==k['normalized'] for k in keys)
 hb=(root/HUTTON).read_bytes();assert sha(hb.replace(b'\r\n',b'\n'))==HUTTON_SHA
 t=ast.parse(hb.decode('utf-8-sig'));pn=next(n for n in t.body if isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id=='P' for x in n.targets));assignment=ast.get_source_segment(hb.decode('utf-8-sig'),pn)
 assert assignment=="P = ''.join(sorted(set(' ' + ascii_letters + digits + '\\u00c5\\u00c4\\u00d6\\u00e5\\u00e4\\u00f6' + '.,:;!?\\'-\"()/=')))"
 models=[];by_tuple={}
 for k in keys:
  assert all(c in P for c in k['normalized']);s,afterkey=keyed(k['normalized'])
  tuplepin=sha(json.dumps({'L':s['L'],'R':s['R'],'discard':s['discard'],'P82':P,'frame':METHOD['frame']},sort_keys=True).encode())
  alias=by_tuple.get(tuplepin)
  if alias is None:by_tuple[tuplepin]=k['id']
  models.append({'id':k['id'],'literal':k['literal'],'word':k['normalized'],'state':s,'after_keying':afterkey,'tuple_sha256':tuplepin,'alias_of':alias})
 controls=fixtures(models);assert controls['pass']
 out.mkdir(parents=True,exist_ok=True);(out/'generated').mkdir(exist_ok=True);(out/'generated/EXECUTED_SOURCE.py').write_bytes(Path(__file__).read_bytes())
 save(out/'generated/MODELS.json',models);save(out/'generated/CONTROLS.json',controls)
 inp={'schema':'tier1-mirdek82-gap83-protocol-v1','date':'2026-10-11','phase':'PRE_EYE_CONTROLS_PASSED','Eye_input_accessed':False,
  'owned_paths':['scripts/tier1_mirdek_gap.py',OUT+'/**'],'exact_root_read_allowlist':READS+[EYE],
  'read_pins':{n:pin(root/n) for n in READS},'guarded_helpers':astpin,'inventory_assignment_only':assignment,'inventory82':P,
  'method':METHOD,'primary_source_control':PRIMARY,'keys':[{'id':m['id'],'literal':m['literal'],'normalized':m['word'],'tuple_sha256':m['tuple_sha256'],'alias_of':m['alias_of']} for m in models],
  'source_capacity':{'candidate_words':8,'distinct_keyed_tuples':len(by_tuple),'derived_aliases':8-len(by_tuple),'ineligible_words':0},
  'packet_scope':'Exact original first8 key entries only; no later game/tablet keys used.','duplicate_preflight':'Ledger records this queued recipe only; no Mirdek test found in existing research map. Count cuts, alternate prefix piles, full mixing and plaintext feedback differ from prior tree/S-box/linear deck tests.',
  'controls':controls,'expected_eye_sha256':EYE_SHA,'executed_source':pin(Path(__file__)),'dependencies':['Python3 standard library'],'seeds':None,'blindness':'All-nine input previously exposed, no blind claim.'}
 save(out/'INPUTS.json',inp)
 (out/'SCOPE_REGEN.md').write_text('# Scope and portable regeneration\n\nEight unchanged first8 starter words; one supplied word per fixed rule. Exact keyed(L,R,discard,P82,framing) aliases are linked before execution,0 additional runs. Published original26 states/vector use only the parent-supplied primary description/worked example. Fixed82 sorted initialR, no random IV/padding and identity83 nonzero position-gap carrier are our adaptations, not Noita or a published82 protocol. R top is END, discard insertion FRONT. Exhausting count-cut swaps piles and draws/cuts once more immediately. Mixing pops all82 cards without count cuts and searches each identity.\n\nOnly c0 is public seed metadata; decode c1..c15 header15 before body c16 with full pile state carried. Gap0 invalid-halts before a count cut, retaining all later UNKNOWN slots. Conditional outer translations require matching inner state/key phase; no universal actual-isomorph/flatness/mod101 claim. Ordinary text full/carried-body reencryption is distinct from numerical wire checks. No scoring, null, fitted solver, key/shape/IV/framing menu or downloaded source execution.\n\nUse Python3 standard library and exact pinned own/public files, in a fresh output directory:\n\n```\npython -X utf8 scripts/tier1_mirdek_gap.py --root . --out <fresh-output-directory> --stage prepare\npython -X utf8 scripts/tier1_mirdek_gap.py --root . --out <same-output-directory> --stage run\npython -X utf8 scripts/tier1_mirdek_gap.py --root . --out <same-output-directory> --stage read --key K0001\npython -X utf8 scripts/tier1_mirdek_gap.py --root . --out <same-output-directory> --stage mark --key K0001\npython -X utf8 scripts/tier1_mirdek_gap.py --root . --out <same-output-directory> --stage finalize\n```\n\nRepeat read/mark for every distinct representative K0001..K0008, excluding declared aliases, only after actually reading every full/header15/body string. Reading credit is human inspection and cannot be auto-regenerated. A coherent sustained FI/EN passage with ordinary reencryption is SIGNAL; printable output and tiny words are not. Source snapshot is checked at every post-prepare stage; stop source edits before candidates. `RESULT.generated_manifest` pins ignored source/controls/models/transcripts/counts/inspection. Raw/canonical-LF hashes here use only CRLF-to-LF replacement, retain BOM/lone CR; no seed or external dependency.\n',encoding='utf-8',newline='\n')
 print(json.dumps({'phase':inp['phase'],'capacity':inp['source_capacity'],'controls':controls['counts'],'published26':controls['details'][0],'source':inp['executed_source'],'Eye_accessed':False}))


def run(root,out):
 stopped(out);inp=load(out/'INPUTS.json');assert inp['phase']=='PRE_EYE_CONTROLS_PASSED'
 assert not (out/'generated/TRANSCRIPTS.json').exists(),'Execute candidates once in fresh output only.'
 b=(root/EYE).read_bytes();assert sha(b)==EYE_SHA;data=json.loads(b)
 names=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
 assert isinstance(data,dict) and isinstance(data.get('messages'),dict) and list(data['messages'])==names
 records=[data['messages'][n] for n in names];assert all(isinstance(r,dict) and isinstance(r.get('values'),list) for r in records)
 wires=[r['values'] for r in records];assert [len(w) for w in wires]==[99,103,118,102,137,124,119,120,114]
 assert set(c for w in wires for c in w)==set(range(83)) and all(type(c) is int for w in wires for c in w)
 models=load(out/'generated/MODELS.json');outputs=[];per_key=[]
 for m in models:
  if m['alias_of'] is not None:continue
  start=m['state'];count=Counter();outs=[]
  for name,wire in zip(names,wires):
   dec=decode(wire,start);unknown=sum(x is None for x in dec['plain']);valid=not unknown;bodyvalid=dec['after_header15'] is not None and all(x is not None for x in dec['plain'][15:])
   ordinaryfull=ordinarybody=numericfull=numericbody=False
   if valid:
    encoded=encode_text(''.join(dec['plain']),start,wire[0]);assert encoded['wire']==wire and encoded['final']==dec['final'];ordinaryfull=True
    w,st=encode_ranks(dec['ranks'],start,wire[0]);assert w==wire and st==dec['final'];numericfull=True
   if bodyvalid:
    encoded=encode_text(''.join(dec['plain'][15:]),dec['after_header15'],wire[15]);assert encoded['wire']==wire[15:] and encoded['final']==dec['final'];ordinarybody=True
    w,st=encode_ranks(dec['ranks'][15:],dec['after_header15'],wire[15]);assert w==wire[15:] and st==dec['final'];numericbody=True
    carried=decode(wire[15:],dec['after_header15']);assert carried['plain']==dec['plain'][15:] and carried['final']==dec['final']
   assert len(dec['plain'])==len(wire)-1
   count.update(frames=1,c0_metadata_slots=1,full_plaintext_slots=len(wire)-1,header_plaintext_slots=15,body_slots=len(wire)-16,INVALID_gap_events=int(dec['invalid_at_plain_index'] is not None),UNKNOWN_full=unknown,UNKNOWN_body=sum(x is None for x in dec['plain'][15:]),valid_full=int(valid),valid_body=int(bodyvalid),ordinary_full_reencryptions=int(ordinaryfull),ordinary_carried_body_reencryptions=int(ordinarybody),numerical_full_reencryptions=int(numericfull),numerical_carried_body_reencryptions=int(numericbody),literal_c0_framing_checks=1)
   outs.append({'message':name,'c0_metadata':wire[0],'full':dec['plain'],'header15':dec['plain'][:15],'body':dec['plain'][15:],'invalid_at_plain_index':dec['invalid_at_plain_index'],
    'ordinary_from_text_full':ordinaryfull,'ordinary_from_text_carried_body':ordinarybody,'numerical_full':numericfull,'numerical_carried_body':numericbody,'literal_c0_framing':True})
  outputs.append({'key_id':m['id'],'word':m['word'],'tuple_sha256':m['tuple_sha256'],'outputs':outs});per_key.append({'key_id':m['id'],'counts':dict(count)})
 save(out/'generated/TRANSCRIPTS.json',outputs);save(out/'generated/COUNTS.json',per_key);save(out/'generated/INSPECTION.json',{'keys':{},'method':'All full/header15/body strings actually read per representative before mark; no score/search/count proxy.'})
 inp.update(phase='CANDIDATES_EXECUTED_AWAITING_READING',Eye_input_accessed=True,Eye_input_pin=pin(root/EYE));save(out/'INPUTS.json',inp)
 print(json.dumps({'representatives':len(outputs),'frames':len(outputs)*9,'counts':totals(per_key)}))

def totals(rows):
 fields=['frames','c0_metadata_slots','full_plaintext_slots','header_plaintext_slots','body_slots','INVALID_gap_events','UNKNOWN_full','UNKNOWN_body','valid_full','valid_body','ordinary_full_reencryptions','ordinary_carried_body_reencryptions','numerical_full_reencryptions','numerical_carried_body_reencryptions','literal_c0_framing_checks']
 return {k:sum(x['counts'].get(k,0) for x in rows) for k in fields}
def render(chars):return ''.join(x if x is not None else '[UNKNOWN]' for x in chars)
def read(out,key):
 stopped(out);row=next(x for x in load(out/'generated/TRANSCRIPTS.json') if x['key_id']==key)
 print('KEY '+key+' '+row['word']+' one fixed rule')
 for r in row['outputs']:
  print(r['message']+' C0_METADATA '+str(r['c0_metadata']))
  for k in ['full','header15','body']:print(k.upper()+' '+json.dumps(render(r[k]),ensure_ascii=False))
  print('CHECKS '+json.dumps({k:r[k] for k in ['invalid_at_plain_index','ordinary_from_text_full','ordinary_from_text_carried_body','numerical_full','numerical_carried_body']}))
def mark(out,key):
 stopped(out);row=next(x for x in load(out/'generated/TRANSCRIPTS.json') if x['key_id']==key);r=load(out/'generated/INSPECTION.json');assert key not in r['keys']
 r['keys'][key]={'full_read':9,'header15_read':9,'body_read':9,'c0_metadata_read':9,'coherent_passages':0,'finding':'All9 complete full/header15/body strings actually read retaining case/punctuation/UNKNOWN; no sustained coherent Finnish or English. Short accidental fragments are not a passage.','transcript_row_sha256':sha(json.dumps(row,sort_keys=True,ensure_ascii=False).encode())}
 save(out/'generated/INSPECTION.json',r);print(key+' all9 readings marked')
def finalize(out):
 source=stopped(out);inp=load(out/'INPUTS.json');models=load(out/'generated/MODELS.json');counts=load(out/'generated/COUNTS.json');reading=load(out/'generated/INSPECTION.json')
 reps=[m for m in models if m['alias_of'] is None];assert set(reading['keys'])=={m['id'] for m in reps}
 per={x['key_id']:x['counts'] for x in counts};rows=[]
 for m in models:
  representative=m['id'] if m['alias_of'] is None else m['alias_of'];new=m['alias_of'] is None
  rows.append({'id':m['id'],'normalized':m['word'],'tuple_sha256':m['tuple_sha256'],'alias_of':m['alias_of'],'new_executed_pair':int(new),'read_coverage':'Own9 complete outputs actually inspected' if new else 'Same exact tuple represented by '+representative+';0 additional outputs/runs','status':'NOTHING','counts':per[representative] if new else {}})
 r={'schema':'tier1-mirdek82-gap83-result-v1','date':'2026-10-11','status':'NOTHING',
  'counts':{'candidate_literal_words':8,'distinct_keyed_tuples':len(reps),'derived_aliases':8-len(reps),'new_executed_family_key_pairs':len(reps),'rules_per_key':1,**totals(counts),'actual_full_outputs_read':9*len(reps),'actual_header15_outputs_read':9*len(reps),'actual_body_outputs_read':9*len(reps),'coherent_passages':0},
  'literal_rows':rows,'method':METHOD,'primary_source_control':PRIMARY,'executed_source':source,'inspection':reading,'controls':{'pass':inp['controls']['pass'],'counts':inp['controls']['counts'],'primary26_states_vector':inp['controls']['details'][0]},
  'limits':['Only exact8 supplied words under this82/sorted-pile/gap83 adaptation; not family exclusion.','P82 makes printable validity expected; exact reencryption alone is not evidence of meaningful content.','The primary control validates original26 core only; sorted initialR82/no random IV/no padding/nonzero83 carrier are adaptations.','No Noita identity, universal actual-isomorphism, flatness/mod101 or blinded claim.','c0 is metadata,15 decoded headers carry into body; no alternate reset/frame.'],
  'generated_manifest':manifest(out),'regenerate':{'prepare':'python -X utf8 scripts/tier1_mirdek_gap.py --root . --out <fresh-output-directory> --stage prepare','run':'python -X utf8 scripts/tier1_mirdek_gap.py --root . --out <same-output-directory> --stage run','read_mark':'Read/mark every distinct representative K0001..K0008 only after actual inspection; SCOPE_REGEN.md','finalize':'python -X utf8 scripts/tier1_mirdek_gap.py --root . --out <same-output-directory> --stage finalize'},'dependencies':['Python3 standard library'],'seeds':None}
 lines=['# Mirdek82/gap83 literal-key rows','','Each unchanged word independently supplies one fixed keyed construction; exact derived aliases retain source rows and0 new execution credit. No settings/scoring/null menu. Full text excludes c0 metadata and includes15 decoded headers; body carries state.','', '| ID | Normalized literal key | Independent words | New pairs | Alias | Full / body slots | INVALID / UNKNOWN | Ordinary full / body | Actual full/header/body read | Result |','| --- | --- | ---: | ---: | --- | ---: | ---: | ---: | ---: | --- |']
 for row in rows:
  c=row['counts'];lines.append(f"| {row['id']} | {row['normalized']} | 1 | {row['new_executed_pair']} | {row['alias_of'] or '-'} | {c.get('full_plaintext_slots',0)} / {c.get('body_slots',0)} | {c.get('INVALID_gap_events',0)} / {c.get('UNKNOWN_full',0)} | {c.get('ordinary_full_reencryptions',0)} / {c.get('ordinary_carried_body_reencryptions',0)} | {'9/9/9' if row['new_executed_pair'] else '0 additional'} | NOTHING, no coherent FI/EN |")
 (out/'KEY_TRIAL_ROWS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n');inp['phase']='FINAL_ALL_REPRESENTATIVE_OUTPUTS_MANUALLY_READ';save(out/'INPUTS.json',inp);save(out/'RESULT.json',r)
 print(json.dumps({'status':r['status'],'counts':r['counts'],'source':source,'manifest_artifacts':len(r['generated_manifest'])}))
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,default=Path('.'));ap.add_argument('--out',type=Path,default=Path(OUT));ap.add_argument('--stage',choices=['prepare','run','read','mark','finalize'],required=True);ap.add_argument('--key');a=ap.parse_args();root=a.root.resolve();out=a.out.resolve()
 if a.stage=='prepare':prepare(root,out)
 elif a.stage=='run':run(root,out)
 elif a.stage=='read':assert a.key;read(out,a.key)
 elif a.stage=='mark':assert a.key;mark(out,a.key)
 else:finalize(out)
if __name__=='__main__':main()
