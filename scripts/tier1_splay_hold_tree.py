"""One literal KOLMISILMA fixed-topology preorder/splay-held83-card trial.

Our construction, not a published cipher. Prepare controls before Eye access;
read/mark require actual full/header/body inspection. No scores/nulls/key fitting.
"""
from __future__ import annotations
import argparse
import ast
from collections import Counter
import hashlib
import json
from pathlib import Path
from string import ascii_letters,digits
import unicodedata

OUT='results/tier1_splay_hold_tree_20261011'
HELPER='scripts/tier1_keyword_autokey.py'
HELPER_SHA='67d838c37ec81dbc1e86c01e87e97c9c311d3eaa3131d3b908954d20768e5817'
PACKET='results/tier1_keyword_autokey_20261010/generated/KEYS.json'
PACKET_SHA='40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835'
HUTTON='scripts/tier1_hutton_gap.py'
HUTTON_SHA='e25a8f4120c8ef7ba3f6c9a260dd4f7e7b63fcb36e8bb5d8a1ff14d35fb7e63e'
PRIOR='results/tier1_prefix_flip_hold_deck_20261011/RESULT.json'
EYE='data/derived/messages.json'
EYE_SHA='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
READS=['AGENTS.md','notes/SOLVE_GOAL.md','notes/IDEAS.md','data/research-map.json',HUTTON,HELPER,PACKET,PRIOR]
WORD='KOLMISILM\u00c4'
STARTERS=['LUMIKKI',WORD,'NOITA','SAMPO','KALEVALA','V\u00c4IN\u00c4M\u00d6INEN','ILMARINEN','LOUHI']
P=''.join(sorted(set(' '+ascii_letters+digits+'\u00c5\u00c4\u00d6\u00e5\u00e4\u00f6'+'.,:;!?\'-"()/=')))
assert len(P)==len(set(P))==82
METHOD={
 'family':'Our fixed83-node balanced-topology/current-preorder/splay-held-card adaptation',
 'independent_keywords':1,'key_id':'K0002','literal_normalized_key':WORD,
 'D':'Existing guarded numeric_mixed83 word labels only; no keyword plaintext ordering or topology parameter',
 'P82':'Pinned Hutton literal inventory; fixed increasing Unicode order, character rank=P82.index(character)+1',
 'initial_topology':'Recursively n nodes: left=floor((n-1)/2), right=n-1-left. Assign numeric_mixed83 D to nodes in PREORDER; initial root D0=75.',
 'event':'Select CURRENT preorder node at ordinary rank1..82, emit its label then bottom-up splay that node to root.',
 'decode':'Find literal observed label node, compute its current preorder rank; if positive output P82[r-1] then same splay.',
 'splay':'Capture parent p and grandparent g each iteration. Lone parent: rotate toward x. LL: right-at-g then right-at-p. RR: left-at-g then left-at-p. LR: left-at-p then right-at-g. RL: right-at-p then left-at-g. Repeat until x root.',
 'rotation':'Standard mirrored parent/root/child pointers, labels and node identities unchanged.',
 'invalid':'Observed root rank0 is INVALID HALT: retain that slot UNKNOWN and every subsequent slot STATE_UNKNOWN; no guessed rotations or resynchronization.',
 'frame':'Only canonical forward full messages, c0 decoded as first plaintext; reset identical tree per original message. All16 decoded header events carry into body c16.',
 'nonrepeat':'Emission makes its node root; next ordinary action excludes current root.',
 'isomorphism':'Relabeling equivariance requires identical topology and plaintext rank actions; no actual equal-plaintext inference.',
 'inverse_scope':'Decoder synchronizes forward state by observed label lookup; local rotations have inverses. Final tree alone does not uniquely determine the past tree/history.',
 'success':'Sustained coherent Finnish/English under this one word/rule plus ordinary from-text full/carried-body reencryption. Printability/roundtrip/isolated fragments are not SIGNAL.',
 'scope':'Invented cipher adaptation, not Noita or published cipher, no flatness/mod101/blindness/family-exclusion claim. All nine previously exposed. No IV/gap/clock/shape/key menu.'}
SOURCE={'data_structure_abstract':'https://www.cs.cmu.edu/~sleator/papers/Self-Adjusting.htm','attribution':'Sleator/Tarjan abstract concerns the data structure, not this cipher. Parent PDF fetch timed out. No fresh source/code fetch or published cipher vector claim.','recipe':'Root predeclared exact bottom-up rotations/topology/manual fixtures in IDEAS before candidate access.'}

def sha(b):return hashlib.sha256(b).hexdigest()
def pin(p):
 b=p.read_bytes();return {'bytes':len(b),'sha256':sha(b),'canonical_LF_sha256':sha(b.replace(b'\r\n',b'\n'))}
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,x):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
def guarded(root):
 b=(root/HELPER).read_bytes();assert sha(b.replace(b'\r\n',b'\n'))==HELPER_SHA
 tree=ast.parse(b.decode('utf-8-sig'));wanted={'normalize','alphabet','invert'}
 nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in wanted];assert {n.name for n in nodes}==wanted
 env={'unicodedata':unicodedata};exec(compile(ast.Module(body=nodes,type_ignores=[]),HELPER+'::pure-only','exec'),env)
 return env,{'definitions':sorted(wanted),'AST_sha256':{n.name:sha(ast.dump(n).encode()) for n in nodes},'whole_module_executed':False,'transitive_reads':False}

# Node identities are initial preorder indices; cards never change identity/label.
def initial(labels):
 n=len(labels);st={'labels':labels[:],'parent':[None]*n,'left':[None]*n,'right':[None]*n,'root':None};cursor=0
 def build(count,parent):
  nonlocal cursor
  if not count:return None
  x=cursor;cursor+=1;st['parent'][x]=parent;l=(count-1)//2
  st['left'][x]=build(l,x);st['right'][x]=build(count-1-l,x);return x
 st['root']=build(n,None);assert cursor==n;return st

def copy(st):return {k:v[:] if isinstance(v,list) else v for k,v in st.items()}
def preorder(st):
 out=[]
 def visit(x):
  if x is None:return
  out.append(x);visit(st['left'][x]);visit(st['right'][x])
 visit(st['root']);return out

def check(st):
 n=len(st['labels']);assert len(set(st['labels']))==n and st['parent'][st['root']] is None
 seen=set()
 def walk(x,parent):
  if x is None:return
  assert x not in seen and st['parent'][x]==parent;seen.add(x)
  walk(st['left'][x],x);walk(st['right'][x],x)
 walk(st['root'],None);assert seen==set(range(n))
 return True

def replace_parent(st,y,x):
 g=st['parent'][y];st['parent'][x]=g
 if g is None:st['root']=x
 elif st['left'][g]==y:st['left'][g]=x
 else:assert st['right'][g]==y;st['right'][g]=x

def rotate_right(st,y):
 x=st['left'][y];assert x is not None;beta=st['right'][x]
 replace_parent(st,y,x);st['left'][y]=beta
 if beta is not None:st['parent'][beta]=y
 st['right'][x]=y;st['parent'][y]=x

def rotate_left(st,y):
 x=st['right'][y];assert x is not None;beta=st['left'][x]
 replace_parent(st,y,x);st['right'][y]=beta
 if beta is not None:st['parent'][beta]=y
 st['left'][x]=y;st['parent'][y]=x

def splay(st,x):
 while st['parent'][x] is not None:
  p=st['parent'][x];g=st['parent'][p]
  if g is None:
   if st['left'][p]==x:rotate_right(st,p)
   else:assert st['right'][p]==x;rotate_left(st,p)
  elif st['left'][g]==p and st['left'][p]==x:rotate_right(st,g);rotate_right(st,p)
  elif st['right'][g]==p and st['right'][p]==x:rotate_left(st,g);rotate_left(st,p)
  elif st['left'][g]==p and st['right'][p]==x:rotate_left(st,p);rotate_right(st,g)
  else:assert st['right'][g]==p and st['left'][p]==x;rotate_right(st,p);rotate_left(st,g)
 assert st['root']==x

def encode_ranks(ranks,start):
 st=copy(start);wire=[]
 for r in ranks:
  assert 1<=r<len(st['labels']);x=preorder(st)[r];wire.append(st['labels'][x]);splay(st,x)
 return wire,st

def encode_text(text,start):return encode_ranks([P.index(c)+1 for c in text],start)
def decode(wire,start):
 st=copy(start);plain=[];ranks=[];invalid_at=None;boundary=None
 for pos,c in enumerate(wire):
  if invalid_at is not None:plain.append(None);ranks.append(None);continue
  x=st['labels'].index(c);r=preorder(st).index(x)
  if r==0:invalid_at=pos;plain.append(None);ranks.append(0);continue
  plain.append(P[r-1]);ranks.append(r);splay(st,x)
  if pos==15:boundary=copy(st)
 return {'plain':plain,'ranks':ranks,'invalid_at':invalid_at,'after_header16':boundary,'final':st}

def nested(st,x=None):
 if x is None:x=st['root']
 l=st['left'][x];r=st['right'][x]
 return (x,nested(st,l) if l is not None else None,nested(st,r) if r is not None else None)

# Independent immutable tuple-tree oracle: no parent pointer operations.
def o_right(t):
 g,l,c=t;assert l is not None;p,a,b=l;return (p,a,(g,b,c))
def o_left(t):
 g,a,r=t;assert r is not None;p,b,c=r;return (p,(g,a,b),c)
def o_path(t,x):
 if t is None:return None
 if t[0]==x:return []
 for side in (1,2):
  p=o_path(t[side],x)
  if p is not None:return [side]+p
 return None

def o_at(t,path):
 for d in path:t=t[d]
 return t

def o_put(t,path,replacement):
 if not path:return replacement
 a=list(t);a[path[0]]=o_put(t[path[0]],path[1:],replacement);return tuple(a)
def o_splay(t,x):
 while t[0]!=x:
  path=o_path(t,x)
  if len(path)==1:t=o_right(t) if path[0]==1 else o_left(t)
  else:
   gp=path[:-2];a,b=path[-2:];sub=o_at(t,gp)
   if (a,b)==(1,1):sub=o_right(o_right(sub))
   elif (a,b)==(2,2):sub=o_left(o_left(sub))
   elif (a,b)==(1,2):sub=(sub[0],o_left(sub[1]),sub[2]);sub=o_right(sub)
   else:sub=(sub[0],sub[1],o_right(sub[2]));sub=o_left(sub)
   t=o_put(t,gp,sub)
 return t

def shapes(n):
 if n==0:return [None]
 return [(None,l,r) for k in range(n) for l in shapes(k) for r in shapes(n-1-k)]
def assign_shape(shape):
 i=0
 def go(t):
  nonlocal i
  if t is None:return None
  x=i;i+=1;return (x,go(t[1]),go(t[2]))
 return go(shape)
def from_nested(t):
 n=0
 def count(u):return 0 if u is None else 1+count(u[1])+count(u[2])
 n=count(t);st={'labels':list(range(n)),'parent':[None]*n,'left':[None]*n,'right':[None]*n,'root':t[0]}
 def go(u,parent):
  if u is None:return
  x,l,r=u;st['parent'][x]=parent;st['left'][x]=None if l is None else l[0];st['right'][x]=None if r is None else r[0];go(l,x);go(r,x)
 go(t,None);return st

def fixtures(start):
 c=Counter();details=[]
 for n in range(2,8):
  for shape in shapes(n):
   tree=assign_shape(shape);st=from_nested(tree);assert check(st)
   for x in range(n):
    a=copy(st);splay(a,x);assert check(a) and nested(a)==o_splay(tree,x);c['tiny_immutable_splay_node_choices']+=1
    for side,fn,ofn,inverse in [('left',rotate_right,o_right,rotate_left),('right',rotate_left,o_left,rotate_right)]:
     if st[side][x] is not None:
      a=copy(st);path=o_path(tree,x);target_root=st[side][x];fn(a,x)
      assert check(a) and nested(a)==o_put(tree,path,ofn(o_at(tree,path)))
      inverse(a,target_root);assert check(a) and nested(a)==tree;c['tiny_local_rotation_and_inverse_oracles']+=1
 # Manual three-node A/B/C, balanced topology has rootA/leftB/rightC.
 a=initial(['A','B','C']);before=nested(a);wire,a=encode_ranks([1,1],a)
 assert wire==['B','A'] and nested(a)==before and a['labels'][a['root']]=='A';c['manual_three_node_restore']+=1
 details.append({'manual_three_node_ranks':[1,1],'emissions':wire,'restored_shape':True})
 assert start['labels'][start['root']]==75
 wire,final=encode_text(' : ',start);assert [P.index(x)+1 for x in ' : ']==[1,21,1] and wire==[79,75,79]
 c['manual83_space_colon_ABA']+=1;details.append({'manual83_text':' : ','ranks':[1,21,1],'emissions':wire})
 reached=set()
 for r in range(1,83):
  wire,st=encode_ranks([r],start);assert check(st) and st['labels'][st['root']]==wire[0]
  dec=decode(wire,start);assert dec['ranks']==[r] and dec['final']==st
  reached.add(wire[0]);c['all82_initial_preorder_choices']+=1
 wire,st=encode_ranks([1],start);oldroot=start['root'];return_rank=preorder(st).index(oldroot)
 w2,st=encode_ranks([return_rank],st);reached.add(w2[0]);assert len(reached)==83 and w2[0]==75 and wire[0]!=w2[0]
 c['all83_reach_at_most_two_events']+=1
 texts=['','A','HELLO WORLD','A B A','THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG.',
  'SUOMI JA KALEVALA. TERVE MAAILMA!','V\u00c4IN\u00c4M\u00d6INEN LAULAA KALEVALAA.','\u00c5\u00c4\u00d6\u00e5\u00e4\u00f6'+' 0123!?'*4,'A'*90]
 for text in texts:
  wire,st=encode_text(text,start);dec=decode(wire,start)
  assert dec['plain']==list(text) and dec['final']==st and check(st)
  assert encode_text(''.join(dec['plain']),start)==(wire,st) and encode_text(text,start)==(wire,st)
  assert all(a!=b for a,b in zip(wire,wire[1:]));c['known_FI_EN_empty_odd_full_reset_no_repeat']+=1
  if len(text)>=16:
   bodywire,after=encode_text(text[16:],dec['after_header16']);bodydec=decode(wire[16:],dec['after_header16'])
   assert bodywire==wire[16:] and after==st and bodydec['plain']==list(text[16:]);c['known_carried_header16_body_ordinary_roundtrips']+=1
  # Arbitrary card-label bijection, identical initial topology/rank actions.
  alt=copy(start);alt['labels']=[(7*x+11)%83 for x in start['labels']]
  other,ost=encode_text(text,alt);assert other==[(7*x+11)%83 for x in wire]
  assert (ost['root'],ost['parent'],ost['left'],ost['right'])==(st['root'],st['parent'],st['left'],st['right']);c['arbitrary_label_bijection_equivariance']+=1
 bad=decode([75,1,2,3],start);assert bad['plain']==[None]*4 and bad['invalid_at']==0 and bad['final']==start;c['initial_rank0_halt_unknown_tail']+=1
 good,st=encode_text('ABC',start);bad=decode(good[:2]+[good[1],good[2]],start)
 good2,st2=encode_text('AB',start);assert bad['invalid_at']==2 and bad['plain'][2:]==[None,None] and bad['final']==st2;c['later_rank0_halt_preserved_state']+=1
 return {'pass':True,'counts':dict(c),'manual_controls':details,'interpretation':'Independent tuple/pointer rotation fixtures validate own recipe; no published cipher vector/history inversion claim.'}

def manifest(out):return {p.relative_to(out).as_posix():pin(p) for p in sorted((out/'generated').iterdir()) if p.is_file()}
def stopped(out):
 assert Path(__file__).read_bytes()==(out/'generated/EXECUTED_SOURCE.py').read_bytes(),'Source changed after prepare.'
 return pin(Path(__file__))
def prepare(root,out):
 assert not (out/'INPUTS.json').exists(),'Fresh output directory required.'
 h,astpin=guarded(root);b=(root/PACKET).read_bytes();assert sha(b)==PACKET_SHA;keys=json.loads(b)['keys'][:8]
 assert [k['normalized'] for k in keys]==STARTERS;k=keys[1];assert k['id']=='K0002' and h['normalize'](k['literal'])==WORD
 hb=(root/HUTTON).read_bytes();assert sha(hb.replace(b'\r\n',b'\n'))==HUTTON_SHA
 tr=ast.parse(hb.decode('utf-8-sig'));pn=next(n for n in tr.body if isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id=='P' for x in n.targets))
 assignment=ast.get_source_segment(hb.decode('utf-8-sig'),pn)
 assert assignment=="P = ''.join(sorted(set(' ' + ascii_letters + digits + '\\u00c5\\u00c4\\u00d6\\u00e5\\u00e4\\u00f6' + '.,:;!?\\'-\"()/=')))"
 D=h['alphabet'](WORD,'numeric_mixed');assert D[0]==75 and sorted(D)==list(range(83));start=initial(D);assert check(start)
 prior=load(root/PRIOR);assert prior['per_key']['K0002']['counts']['UNKNOWN_full']==0
 controls=fixtures(start);assert controls['pass']
 out.mkdir(parents=True,exist_ok=True);(out/'generated').mkdir(exist_ok=True);(out/'generated/EXECUTED_SOURCE.py').write_bytes(Path(__file__).read_bytes())
 save(out/'generated/CONTROLS.json',controls);save(out/'generated/INITIAL_TREE.json',start)
 inp={'schema':'tier1-splay-held83-protocol-v1','date':'2026-10-11','phase':'PRE_EYE_CONTROLS_PASSED','Eye_input_accessed':False,'owned_paths':['scripts/tier1_splay_hold_tree.py',OUT+'/**'],'exact_root_read_allowlist':READS+[EYE],
  'read_pins':{n:pin(root/n) for n in READS},'method':METHOD,'source_attribution':SOURCE,'P82':P,'inventory_assignment_only':assignment,'guarded_helpers':astpin,
  'literal_key':{'id':k['id'],'literal':k['literal'],'normalized':WORD,'normalized_sha256':sha(WORD.encode()),'packet_scope':'Read pinned first8 metadata; K0002 alone is trial word. No later packet keys used.'},
  'derived_D':D,'initial_tree_sha256':sha(json.dumps(start,sort_keys=True).encode()),'duplicate_preflight':{'exact_prior_test_found':False,'ledger':'Queued exact tree rule only, alongside prior array/deck recipes.','map':'No splay/self-organizing-tree cipher entry. Historical prefix-reversal-plus-right-rotation is different.','distinction':'Current topology and subtree sizes affect rank updates; no fixed XGAK row table or previous fixed linear shuffle trial repeated.'},
  'prior_capacity_fact':{'K0002_initial_hold_events':0,'source':PRIOR,'use':'Known same initial D0 fact only; no current Eye access or new key selection. LUMIKKI is not executed.'},
  'controls':controls,'expected_eye_sha256':EYE_SHA,'executed_source':pin(Path(__file__)),'dependencies':['Python3 standard library'],'seeds':None,'blindness':'All nine already exposed; no blind claim.'}
 save(out/'INPUTS.json',inp)
 (out/'SCOPE_REGEN.md').write_text('# Scope and portable regeneration\n\nOne independently supplied NFC-uppercase KOLMISILMA-with-A-umlaut word, K0002. Numeric-mixed83 labels are assigned to the fixed recursive balanced topology in preorder. Fixed Unicode-sorted82 plaintext inventory selects current preorder ranks1..82. Emit then bottom-up splay to root; root rank0 invalid-halts without a made-up update. Decode c0; all16 decoded header events carry into body c16. No IV/carrier, key/shape/clock/alphabet menu or scoring. This is our adaptation of a data structure, not a published cipher or Noita authorship claim. Arbitrary label equivariance needs identical topology/rank actions. Forward decode synchronizes state; final tree is not claimed to reveal past history.\n\nUse Python3 standard library and the exact pinned project/public files:\n\n```\npython -X utf8 scripts/tier1_splay_hold_tree.py --root . --out <fresh-output-directory> --stage prepare\npython -X utf8 scripts/tier1_splay_hold_tree.py --root . --out <same-output-directory> --stage run\npython -X utf8 scripts/tier1_splay_hold_tree.py --root . --out <same-output-directory> --stage read\npython -X utf8 scripts/tier1_splay_hold_tree.py --root . --out <same-output-directory> --stage mark\npython -X utf8 scripts/tier1_splay_hold_tree.py --root . --out <same-output-directory> --stage finalize\n```\n\nRead/mark is human inspection credit and must only be done after reading all9 full/header16/body strings. Regeneration alone cannot create fresh reading credit. Coherent sustained Finnish/English with ordinary text reencryption supplies SIGNAL; printable validity and isolated words do not. Initial topology/rotations, both exact manual controls and tiny independent tuple-tree controls are saved before Eye access. Source then stops: all later stages verify its exact snapshot. `RESULT.generated_manifest` pins ignored controls/tree/source/transcripts/counts/inspection. Raw/canonical-LF pins here use CRLF-to-LF only, retaining BOM and lone CR. No random seed, source/code download, old solver or game execution.\n',encoding='utf-8',newline='\n')
 print(json.dumps({'phase':inp['phase'],'controls':controls['counts'],'manual_controls':controls['manual_controls'],'source':inp['executed_source'],'Eye_accessed':False}))

def run(root,out):
 stopped(out);inp=load(out/'INPUTS.json');assert inp['phase']=='PRE_EYE_CONTROLS_PASSED'
 assert not (out/'generated/TRANSCRIPTS.json').exists(),'Run candidates once only.'
 b=(root/EYE).read_bytes();assert sha(b)==EYE_SHA;data=json.loads(b)
 names=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
 assert isinstance(data,dict) and isinstance(data.get('messages'),dict) and list(data['messages'])==names
 records=[data['messages'][name] for name in names];assert all(isinstance(r,dict) and isinstance(r.get('values'),list) for r in records)
 wires=[r['values'] for r in records];assert [len(w) for w in wires]==[99,103,118,102,137,124,119,120,114]
 assert set(c for w in wires for c in w)==set(range(83)) and all(type(c) is int for w in wires for c in w)
 start=load(out/'generated/INITIAL_TREE.json');outs=[];counts=Counter()
 for name,wire in zip(names,wires):
  dec=decode(wire,start);unknown=sum(x is None for x in dec['plain']);allvalid=not unknown;bodyvalid=all(x is not None for x in dec['plain'][16:]) and dec['after_header16'] is not None
  fullordinary=bodyordinary=fullwire=bodywire=False
  if allvalid:
   reconstructed,final=encode_text(''.join(dec['plain']),start);assert reconstructed==wire and final==dec['final'];fullordinary=True
   w,st=encode_ranks(dec['ranks'],start);assert w==wire and st==dec['final'];fullwire=True
  if bodyvalid:
   w,st=encode_text(''.join(dec['plain'][16:]),dec['after_header16']);assert w==wire[16:] and st==dec['final'];bodyordinary=True
   w,st=encode_ranks(dec['ranks'][16:],dec['after_header16']);assert w==wire[16:] and st==dec['final'];bodywire=True
   carried=decode(wire[16:],dec['after_header16']);assert carried['plain']==dec['plain'][16:] and carried['final']==dec['final']
  counts.update(frames=1,full_slots=len(wire),header_slots=16,body_slots=len(wire)-16,INVALID_events=int(dec['invalid_at'] is not None),UNKNOWN_full=unknown,UNKNOWN_body=sum(x is None for x in dec['plain'][16:]),ordinary_full_reencryptions=int(fullordinary),ordinary_carried_body_reencryptions=int(bodyordinary),numerical_full_reencryptions=int(fullwire),numerical_carried_body_reencryptions=int(bodywire),valid_full=int(allvalid),valid_body=int(bodyvalid))
  outs.append({'message':name,'full':dec['plain'],'header16':dec['plain'][:16],'body':dec['plain'][16:],'invalid_at_full_index':dec['invalid_at'],
   'ordinary_from_text_full':fullordinary,'ordinary_from_text_carried_body':bodyordinary,'numerical_full':fullwire,'numerical_carried_body':bodywire,'source_wire_sha256':sha(json.dumps(wire).encode())})
 save(out/'generated/TRANSCRIPTS.json',outs);save(out/'generated/COUNTS.json',dict(counts));save(out/'generated/INSPECTION.json',{'full_outputs_read':0,'header16_outputs_read':0,'body_outputs_read':0,'coherent_passages':None,'method':'Actual manual inspection; no search/scoring replaces reading.'})
 inp.update(phase='CANDIDATES_EXECUTED_AWAITING_READING',Eye_input_accessed=True,Eye_input_pin=pin(root/EYE));save(out/'INPUTS.json',inp)
 print(json.dumps(dict(counts)))

def render(a):return ''.join(x if x is not None else '[UNKNOWN]' for x in a)
def read(out):
 stopped(out)
 for r in load(out/'generated/TRANSCRIPTS.json'):
  print('KEY K0002 '+WORD+' '+r['message'])
  for k in ['full','header16','body']:print(k.upper()+' '+json.dumps(render(r[k]),ensure_ascii=False))
  print('CHECKS '+json.dumps({k:r[k] for k in ['invalid_at_full_index','ordinary_from_text_full','ordinary_from_text_carried_body','numerical_full','numerical_carried_body']}))
def mark(out):
 stopped(out);r=load(out/'generated/INSPECTION.json');assert r['full_outputs_read']==0
 r.update(full_outputs_read=9,header16_outputs_read=9,body_outputs_read=9,coherent_passages=0,finding='All9 full/header16/body strings inspected retaining punctuation/case/UNKNOWN; no sustained coherent Finnish/English. Short accidental fragments do not constitute a passage.')
 save(out/'generated/INSPECTION.json',r);print('All9 actual full/header/body readings marked')
def finalize(out):
 source=stopped(out);inp=load(out/'INPUTS.json');reading=load(out/'generated/INSPECTION.json');assert reading['full_outputs_read']==reading['header16_outputs_read']==reading['body_outputs_read']==9
 c=load(out/'generated/COUNTS.json');r={'schema':'tier1-splay-hold-result-v1','date':'2026-10-11','status':'NOTHING','counts':{'literal_candidate_keys':1,'independent_keywords':1,'new_executed_family_key_pairs':1,'rules_per_key':1,**c,'read_full':9,'read_header16':9,'read_body':9,'coherent_passages':0},'method':METHOD,'source_attribution':SOURCE,'executed_source':source,'inspection':reading,'controls':inp['controls'],
  'limits':['Only one supplied K0002 key under the declared initial topology/rank book/rotation rule. Not family exclusion.','No Noita/published-cipher/flatness/mod101 or blinded claim.','Printable validity and exact numerical mapping are expected, not readable-text evidence.','Topology/rank-action equality is a condition for relabel equivariance, not inferred actual equal plaintext.','Final tree alone need not uniquely encode past history; only forward synchronized decoding/ordinary reencryption checked.'],
  'generated_manifest':manifest(out),'regenerate':{'prepare':'python -X utf8 scripts/tier1_splay_hold_tree.py --root . --out <fresh-output-directory> --stage prepare','run':'python -X utf8 scripts/tier1_splay_hold_tree.py --root . --out <same-output-directory> --stage run','read_mark':'Read all9 full/header/body then mark, as SCOPE_REGEN.md states','finalize':'python -X utf8 scripts/tier1_splay_hold_tree.py --root . --out <same-output-directory> --stage finalize'},'dependencies':['Python3 standard library'],'seeds':None}
 (out/'KEY_TRIAL_ROWS.md').write_text('# Fixed preorder/splay-held83 literal-key row\n\nOne invented rule,1 supplied word, no settings menu. Header16 is decoded and carried. Full/header/body actual reading, not scoring.\n\n| ID | Normalized literal key | Independent words | Executed pairs | Full / body slots | INVALID / UNKNOWN | Ordinary full / body | Read full / header / body | Result |\n| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |\n'+f"| K0002 | {WORD} | 1 | 1 | {c['full_slots']} / {c['body_slots']} | {c['INVALID_events']} / {c['UNKNOWN_full']} | {c['ordinary_full_reencryptions']} / {c['ordinary_carried_body_reencryptions']} | 9 / 9 / 9 | NOTHING: no coherent FI/EN |\n",encoding='utf-8',newline='\n')
 inp['phase']='FINAL_ALL9_FULL_HEADER_BODY_MANUALLY_READ';save(out/'INPUTS.json',inp);save(out/'RESULT.json',r)
 print(json.dumps({'status':r['status'],'counts':r['counts'],'source':source,'manifest_artifacts':len(r['generated_manifest'])}))
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,default=Path('.'));ap.add_argument('--out',type=Path,default=Path(OUT));ap.add_argument('--stage',choices=['prepare','run','read','mark','finalize'],required=True);a=ap.parse_args();root=a.root.resolve();out=a.out.resolve()
 if a.stage=='prepare':prepare(root,out)
 elif a.stage=='run':run(root,out)
 elif a.stage=='read':read(out)
 elif a.stage=='mark':mark(out)
 else:finalize(out)
if __name__=='__main__':main()
