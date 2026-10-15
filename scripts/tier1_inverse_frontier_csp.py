#!/usr/bin/env python3
"""Synthetic-only inverse-frontier CSP gate21; no canonical input interface."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import time

ALPHABETS={'EN27':'ABCDEFGHIJKLMNOPQRSTUVWXYZ ','FI30':'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 ',
 'EN31':'ABCDEFGHIJKLMNOPQRSTUVWXYZ .,!?' , 'FI34':'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 .,!?' }
NAMES=('east1','west1','east2','west2','east3','west3','east4','west4','east5')
LENGTHS=dict(zip(NAMES,(99,103,118,102,137,124,119,120,114)))
GROUPS={'G24':('east1','west1','east2'),'G20':('east4','west4','east5')}
CONTEXT=('AGENTS.md','notes/SOLVE_GOAL.md','notes/IDEAS.md','notes/ARBITRARY_INVERSE_DECK_PLAN_20261015.md','notes/INVERSE_FRONTIER_GATE_PLAN_20261015.md')
STRICT=('AGENTS.md','notes/SOLVE_GOAL.md','notes/INVERSE_FRONTIER_GATE_PLAN_20261015.md')
STRATEGY={
 'model':'B arbitrary83-permutation; j=p+v; emitD[j]; Dnext[i]=D[j+J(i)],J0=0,Jx=inverse',
 'plaintext':'exact supplied canonical small inventory; c0metadata/c1text/15headercarry/commonreset',
 'initial':'one G24 short crib forces partial B for each v; do not fill absent labels',
 'offset_order':'all83 v0..82, round-robin one popped DFS node per nonempty offset stack per round',
 'node_order':'singleton propagation; MRV frontier card; tie numeric card; ascending original-slot children via descending stack pushes',
 'state':'pending siblings share immutable parent state/map; only the selected assignment is copied on pop',
 'domains':'intersect legal original slots at every blocked occurrence of the same unmapped card, remove assigned slots',
 'matching':'deterministic full Hall matching on frontier-card domains at each branching state; numeric slots, cards sorted by domain size then label',
 'zero':'first cut0 legal, later0 illegal; unusedzero letter legal',
 'terminal':'all messages consumed AND all83 book entries; unseen labels yield PARTIAL and never get filled',
 'success':'first complete B/v with exact allnine re-encryption; no uniqueness or equivalence claim',
 'budget_wall_seconds_per_case':120,'budget_expanded_nodes_per_case':250000,
 'expanded_node':'each popped state, including a contradictory crib-root, counts once; forced singleton assignments do not add nodes',
 'budget_total_cases':4,'resampling_or_reruns':False,'phase_deadline_UTC':'2026-10-15 07:05:32 UTC',
 'gate':'independent evaluator must find >=3/4 exact B,v and plaintext recoveries before any separately authorized actual campaign',
 'canonical_access':False,'blindness':'answers outside solver worktree; not OS-enforced'}

def utc():return time.strftime('%Y-%m-%d %H:%M:%S UTC',time.gmtime())
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(path):
 b=Path(path).read_bytes();return {'bytes':len(b),'sha256':sha(b)}
def dump(path,obj):
 Path(path).parent.mkdir(parents=True,exist_ok=True)
 Path(path).write_bytes((json.dumps(obj,ensure_ascii=True,sort_keys=True,indent=2)+'\n').encode('ascii'))
def load(path):return json.loads(Path(path).read_bytes().decode('utf-8-sig'))
def phase_expired():return time.gmtime()[:6]>=(2026,10,15,7,5,32)
def bits(mask):
 while mask:
  bit=mask & -mask;yield bit.bit_length()-1;mask-=bit

def hall(domains):
 """Exact matching for the presently blocked variables only."""
 match={}
 def augment(card,seen):
  for slot in bits(domains[card]):
   if slot in seen:continue
   seen.add(slot)
   if slot not in match or augment(match[slot],seen):match[slot]=card;return True
  return False
 for card in sorted(domains,key=lambda c:(domains[c].bit_count(),c)):
  if not augment(card,set()):return False
 return True

class RoundRobin:
 def __init__(self,roots):self.stacks=[[root] for root in roots];self.next=0;self.q=len(roots)
 def pop(self):
  for unused in range(self.q):
   v=self.next;self.next=(self.next+1)%self.q
   if self.stacks[v]:return v,self.stacks[v].pop()
  return None
 def push_children(self,v,base,card,slots):
  # Immutable parent tuples are shared among all pending siblings.
  B,state,used=base
  for slot in sorted(slots,reverse=True):self.stacks[v].append((B,state,used,(card,slot)))

def inverse_table(q):return tuple([0]+[pow(i,-1,q) for i in range(1,q)])

def literal(ranks,B,v,q):
 J=inverse_table(q);D=list(B);out=[]
 for p in ranks:
  j=(p+v)%q;out.append(D[j]);rotated=D[j:]+D[:j]
  nxt=[None]*q
  for old in range(q):nxt[J[old]]=rotated[old]
  D=nxt
 return out

def complete_decode(cipher,B,v,n,q):
 J=inverse_table(q);D=list(B);ranks=[]
 for t,c in enumerate(cipher):
  j=D.index(c);p=(j-v)%q
  if p>=n or (t and j==0):return None
  ranks.append(p);D=[D[(j+J[i])%q] for i in range(q)]
 return ranks

class Engine:
 def __init__(self,q,n,ciphers,crib,crib_members):
  self.q=q;self.n=n;self.J=inverse_table(q);self.ciphers=tuple(tuple(c) for c in ciphers)
  self.crib=tuple(crib);self.crib_members=tuple(crib_members);self.stats=Counter()
  self.ident=tuple(range(q));self.allmask=(1<<q)-1
  self.cut_masks=tuple(sum(1<<((p+v)%q) for p in range(n)) for v in range(q))
 def initial(self,v):
  invB=[-1]*self.q;used=0;F=list(range(self.q))
  for t,p in enumerate(self.crib):
   j=(p+v)%self.q
   if t and j==0:return None
   slot=F[j];cards=[self.ciphers[m][t] for m in self.crib_members]
   if len(set(cards))!=1:return None
   c=cards[0]
   if invB[c]!=-1 and invB[c]!=slot:return None
   if invB[c]==-1 and (used>>slot)&1:return None
   invB[c]=slot;used|=1<<slot;F=[F[(j+self.J[i])%self.q] for i in range(self.q)]
  state=tuple((0,self.ident) for unused in self.ciphers)
  return (tuple(invB),state,used,None)
 def scan(self,v,invB,state,used):
  """Advance mapped outputs, then intersect domains of every blocked card."""
  q=self.q;J=self.J;legal=self.cut_masks[v];updated=[];domains={};all_done=True
  for cipher,(t,Finv) in zip(self.ciphers,state):
   while t<len(cipher) and invB[cipher[t]]!=-1:
    slot=invB[cipher[t]];j=Finv[slot]
    if not ((legal>>j)&1) or (t>0 and j==0):return None,None,'INVALID_KNOWN'
    Finv=tuple(J[(a-j)%q] for a in Finv);t+=1
   updated.append((t,Finv))
   if t<len(cipher):
    all_done=False;c=cipher[t];available=legal if t==0 else legal&~1;domain=0
    for slot,j in enumerate(Finv):
     if not ((used>>slot)&1) and ((available>>j)&1):domain|=1<<slot
    if c in domains:domain&=domains[c]
    domains[c]=domain
    if domain==0:return None,None,'EMPTY_DOMAIN'
  return tuple(updated),domains,'TERMINAL' if all_done else 'FRONTIER'
 def propagate(self,v,node,check_budget):
  invB,state,used,assignment=node;invB=list(invB)
  if assignment is not None:
   c,slot=assignment
   if invB[c]!=-1 or ((used>>slot)&1):raise AssertionError('invalid pending child')
   invB[c]=slot;used|=1<<slot
  while True:
   check_budget();state,domains,status=self.scan(v,invB,state,used)
   if status in ('INVALID_KNOWN','EMPTY_DOMAIN'):
    self.stats[status]+=1;return 'CONTRADICTION',None
   if status=='TERMINAL':
    if any(x==-1 for x in invB):self.stats['PARTIAL_TERMINALS']+=1;return 'PARTIAL',None
    return 'COMPLETE',(tuple(invB),state,used)
   singleton=min((c for c,d in domains.items() if d.bit_count()==1),default=None)
   if singleton is not None:
    slot=next(bits(domains[singleton]));invB[singleton]=slot;used|=1<<slot;self.stats['FORCED_ASSIGNMENTS']+=1;continue
   self.stats['HALL_CHECKS']+=1
   if not hall(domains):self.stats['HALL_CONTRADICTIONS']+=1;return 'CONTRADICTION',None
   card=min(domains,key=lambda c:(domains[c].bit_count(),c))
   return 'BRANCH',((tuple(invB),state,used),card,tuple(bits(domains[card])))

class BudgetStop(Exception):pass

def search(engine,node_limit,seconds,phase_guard=False):
 start=time.monotonic();expanded=0;per_v=[0]*engine.q;first_visits=[];candidate=None;stop='EXHAUSTED'
 def budget():
  if phase_guard and phase_expired():raise BudgetStop('PHASE_CAPPED')
  if time.monotonic()-start>=seconds:raise BudgetStop('WALL_CAPPED')
 # Root crib validation is within the wall budget; every offset obtains a stack.
 roots=[]
 for v in range(engine.q):roots.append(engine.initial(v))
 rr=RoundRobin(roots)
 try:
  while True:
   budget()
   if expanded>=node_limit:raise BudgetStop('NODE_CAPPED')
   item=rr.pop()
   if item is None:break
   v,node=item;expanded+=1;per_v[v]+=1
   if len(first_visits)<engine.q*2:first_visits.append(v)
   if node is None:engine.stats['CRIB_ROOT_CONTRADICTIONS']+=1;continue
   status,data=engine.propagate(v,node,budget)
   if status=='BRANCH':base,card,slots=data;rr.push_children(v,base,card,slots)
   elif status=='COMPLETE':
    invB,state,used=data;B=[None]*engine.q
    for card,slot in enumerate(invB):B[slot]=card
    assert len(set(B))==engine.q and None not in B
    ranks=[complete_decode(c,B,v,engine.n,engine.q) for c in engine.ciphers]
    if any(r is None for r in ranks):raise AssertionError('complete candidate failed decode')
    assert all(literal(r,B,v,engine.q)==list(c) for r,c in zip(ranks,engine.ciphers))
    candidate={'B':B,'v':v,'ranks':ranks,'all_messages_reencrypted':True,'unique_key_claim':False}
    stop='COMPLETE_SOLUTION';break
 except BudgetStop as e:stop=str(e)
 return {'status':stop,'expanded_nodes':expanded,'elapsed_seconds':time.monotonic()-start,'per_v_expanded':per_v,
  'first_expansion_offsets':first_visits,'offsets_represented_in_initial_roots':engine.q,
  'remaining_dfs_nodes':sum(len(s) for s in rr.stacks),'statistics':dict(engine.stats),'candidate':candidate,
  'node_budget':node_limit,'wall_seconds_budget':seconds,'uniqueness_claim':False}

def controls():
 rows=[]
 def check(name,condition,**info):
  if not condition:raise AssertionError(name)
  rows.append(dict(name=name,status='PASS',**info))
 q=7;n=3;v=3;B=[3,1,6,0,5,2,4]
 ranks=[0,1,2,0,2,1,1,0,2,2,1,0,1,2,0,1,2,0,0,1]
 cipher=literal(ranks,B,v,q)
 check('literal_full_roundtrip',complete_decode(cipher,B,v,n,q)==ranks)
 e=Engine(q,n,[cipher,cipher],ranks[:4],[0,1]);node=e.initial(v)
 check('forced_crib_assignments_true',node is not None and all(slot==-1 or B[slot]==card for card,slot in enumerate(node[0])))
 # True original slot belongs to every frontier intersection.
 state,domains,status=e.scan(v,*node[:3])
 check('mapped_frontier_propagation',status in ('FRONTIER','TERMINAL'))
 if domains:
  check('true_slot_multi_frontier_intersection',all((domain>>B.index(card))&1 for card,domain in domains.items()))
 else:check('true_slot_multi_frontier_intersection',True,fully_identified_public_control=True)
 rawstate=((0,tuple(range(q))),(0,tuple(reversed(range(q)))))
 ee=Engine(q,n,[[1],[1]],[],[]);inv=tuple([-1]*q)
 _,domains,status=ee.scan(0,inv,rawstate,0)
 check('conflicting_repeated_frontier_intersection',status=='EMPTY_DOMAIN')
 check('Hall_conflict_three_into_two',not hall({0:3,1:3,2:3}))
 check('Hall_positive',hall({0:3,1:6,2:12}))
 # One known card is forced to an illegal plaintext position.
 wrong=[-1]*q;wrong[1]=6;bad=Engine(q,n,[[1]],[],[])
 check('invalid_known_card_branch',bad.scan(0,wrong,((0,tuple(range(q))),),1<<6)[2]=='INVALID_KNOWN')
 partial=Engine(q,n,[[B[3]]],[],[]);mp=[-1]*q;mp[B[3]]=3
 status,data=partial.propagate(v,(tuple(mp),((0,tuple(range(q))),),1<<3,None),lambda:None)
 check('terminal_unseen_labels_PARTIAL',status=='PARTIAL' and data is None)
 rr=RoundRobin([('root',i) for i in range(83)]);seen=[]
 for unused in range(83):
  z,node=rr.pop();seen.append(z);rr.stacks[z].append(('child',z))
 check('balanced_all83_first_round',seen==list(range(83)))
 seen2=[rr.pop()[0] for unused in range(83)]
 check('balanced_all83_second_round',seen2==list(range(83)))
 rr=RoundRobin([None]);rr.stacks[0]=[];rr.push_children(0,((1,),((2,),),0),4,(3,1,2))
 check('ascending_DFS_child_slots',[rr.pop()[1][3][1] for unused in range(3)]==[1,2,3])
 en=Engine(q,n,[cipher,cipher],[],[]);limited=search(en,1,10)
 check('expanded_node_limit',limited['expanded_nodes']==1 and limited['status']=='NODE_CAPPED')
 ew=Engine(q,n,[cipher],[],[]);wall=search(ew,1000,0)
 check('wall_limit',wall['expanded_nodes']==0 and wall['status']=='WALL_CAPPED')
 # Complete public toy search must return a literal-valid full book, not necessarily its planted alias.
 es=Engine(q,n,[cipher,cipher],ranks,[0,1]);sol=search(es,20000,10)
 check('public_toy_complete_key_and_replay',sol['status']=='COMPLETE_SOLUTION' and sol['candidate']['all_messages_reencrypted'] and len(sol['candidate']['B'])==q)
 firstzero=literal([0,1,2],list(range(q)),0,q)
 check('first_zero_legal',complete_decode(firstzero,list(range(q)),0,n,q)==[0,1,2])
 laterzero=literal([1,0],list(range(q)),0,q)
 check('later_zero_illegal',laterzero[0]==laterzero[1] and complete_decode(laterzero,list(range(q)),0,n,q) is None)
 unused=literal([0,2,0],list(range(q)),6,q)
 check('unused_zero_letter_legal',complete_decode(unused,list(range(q)),6,n,q)==[0,2,0])
 check('canonical_small_orders',[len(x) for x in ALPHABETS.values()]==[27,30,31,34] and ALPHABETS['EN31'].endswith(' .,!?' ))
 return {'status':'PASS','checks':rows,'check_count':len(rows),'fresh_gate_case_credit':0,'canonical_reads':0,
  'public_toy':{'q':q,'n':n,'B':B,'v':v,'ranks':ranks,'cipher':cipher},'strategy':STRATEGY}

def run_prepare(root,out):
 result=controls();sp=pin(Path(__file__));result['source_pin']=sp;dump(out/'CONTROLS.json',result)
 contexts={rel:pin(root/rel) for rel in CONTEXT}
 dump(out/'PREPARE.json',{'status':'SOURCE_CONTROL_STRATEGY_SEALED_WAIT_PACKET','source_pin':sp,'strategy':STRATEGY,
  'context_pins':contexts,'strict_paths':list(STRICT),'controls_pin':pin(out/'CONTROLS.json'),'canonical_reads':0,'packet_reads':0,
  'created_UTC':utc(),'public_controls_not_gate_credit':True})
 dump(out/'STRATEGY.json',STRATEGY)
 (out/'generated').mkdir(parents=True,exist_ok=True);(out/'generated/SOURCE_SNAPSHOT.py').write_bytes(Path(__file__).read_bytes())
 print(json.dumps({'status':'READY_WAIT_ROOT_PACKET','source_pin':sp,'checks':result['check_count'],'controls_pin':pin(out/'CONTROLS.json'),'strategy_pin':pin(out/'STRATEGY.json'),'packet_reads':0}))

def validate_packet(packet):
 if not isinstance(packet,dict) or set(packet)-{'schema','cases','packet_id'}:raise ValueError('unexpected packet fields')
 cases=packet.get('cases')
 if not isinstance(cases,list) or len(cases)!=4:raise ValueError('four cases required')
 seen=set()
 for idx,case in enumerate(cases):
  if not isinstance(case,dict) or set(case)!={'id','inventory_id','messages','crib'}:raise ValueError('case fields')
  if not isinstance(case['id'],str) or case['id'] in seen:raise ValueError('case id')
  seen.add(case['id'])
  aid=tuple(ALPHABETS)[idx]
  if case['inventory_id']!=aid:raise ValueError('inventory order')
  messages=case['messages']
  if not isinstance(messages,dict) or set(messages)!=set(NAMES):raise ValueError('nine message names')
  for name in NAMES:
   c=messages[name]
   if not isinstance(c,list) or len(c)!=LENGTHS[name] or any(type(x)is not int or not 0<=x<83 for x in c):raise ValueError('message labels/lengths')
  for group,members in GROUPS.items():
   length=24 if group=='G24' else 20
   if any(messages[m][1:length+1]!=messages[members[0]][1:length+1] for m in members):raise ValueError('shared starts')
  crib=case['crib']
  if not isinstance(crib,dict) or set(crib)!={'group','text','canonical_start'} or crib['group']!='G24' or crib['canonical_start']!=1:raise ValueError('crib fields')
  text=crib['text']
  if not isinstance(text,str) or len(text)!=(7,9,12,16)[idx] or not set(text)<=set(ALPHABETS[aid]):raise ValueError('exact short crib')
 return cases

def run_packet(root,out,packet_path):
 if phase_expired():raise RuntimeError('phase deadline reached; do not launch')
 prep=load(out/'PREPARE.json')
 if pin(Path(__file__))!=prep['source_pin'] or STRATEGY!=prep['strategy']:raise ValueError('source/strategy changed')
 if pin(out/'CONTROLS.json')!=prep['controls_pin'] or load(out/'CONTROLS.json')['status']!='PASS':raise ValueError('controls changed')
 for rel in STRICT:
  if pin(root/rel)!=prep['context_pins'][rel]:raise ValueError('authority changed: '+rel)
 with (out/'GATE_STARTED.json').open('xb') as f:f.write((json.dumps({'attempt':1,'UTC':utc(),'source_pin':prep['source_pin']})+'\n').encode('ascii'))
 raw=packet_path.read_bytes();cases=validate_packet(json.loads(raw.decode('utf-8-sig')))
 packet_pin={'bytes':len(raw),'sha256':sha(raw)};results=[];started=time.monotonic()
 for idx,case in enumerate(cases):
  alphabet=ALPHABETS[case['inventory_id']];cipher=[case['messages'][name][1:] for name in NAMES]
  crib=[alphabet.index(ch) for ch in case['crib']['text']]
  engine=Engine(83,len(alphabet),cipher,crib,tuple(NAMES.index(m) for m in GROUPS['G24']))
  result=search(engine,250000,120,phase_guard=True);result['id']=case['id'];result['inventory_id']=case['inventory_id']
  result['nodes']=result['expanded_nodes'];result['all_v_initialized']=result['offsets_represented_in_initial_roots']==83
  result['partial_terminal_count']=result['statistics'].get('PARTIAL_TERMINALS',0)
  candidate=result.pop('candidate')
  if candidate is not None:
   result['B']=candidate['B'];result['v']=candidate['v']
   result['plaintext']={name:''.join(alphabet[p] for p in ranks) for name,ranks in zip(NAMES,candidate['ranks'])}
   result['all_messages_reencrypted']=True
  results.append(result);dump(out/('CASE_%02d.json'%(idx+1)),result)
  print(json.dumps({'case':case['id'],'status':result['status'],'nodes':result['nodes'],'elapsed_seconds':result['elapsed_seconds'],'candidate':'B' in result}),flush=True)
 sealed={'status':'FOUR_OUTPUTS_SEALED_AWAIT_INDEPENDENT_EVALUATION','source_pin':prep['source_pin'],'packet_pin':packet_pin,'strategy':STRATEGY,
  'cases':results,'actual_attempts':1,'packet_reads':1,'canonical_reads':0,'elapsed_seconds':time.monotonic()-started,'sealed_UTC':utc(),
  'complete_candidate_count':sum('B' in r for r in results),'exact_key_recovery':'NOT_YET_EVALUATED','exact_plaintext_recovery':'NOT_YET_EVALUATED',
  'no_tuning_or_rerun':True,'gate_pass_claim':False}
 dump(out/'SEALED_OUTPUTS.json',sealed)
 files=('CONTROLS.json','PREPARE.json','STRATEGY.json','GATE_STARTED.json','CASE_01.json','CASE_02.json','CASE_03.json','CASE_04.json','SEALED_OUTPUTS.json','generated/SOURCE_SNAPSHOT.py')
 dump(out/'MANIFEST.json',{'files':{name:pin(out/name) for name in files},'source_pin':prep['source_pin'],'packet_pin':packet_pin,'created_UTC':utc()})
 print(json.dumps({'status':sealed['status'],'complete_candidates':sealed['complete_candidate_count'],'sealed_pin':pin(out/'SEALED_OUTPUTS.json'),'elapsed_seconds':sealed['elapsed_seconds']}))

if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--mode',choices=('prepare','run'),required=True)
 parser.add_argument('--root',type=Path,required=True);parser.add_argument('--out',type=Path,required=True);parser.add_argument('--packet',type=Path)
 a=parser.parse_args();a.out.mkdir(parents=True,exist_ok=True)
 if a.mode=='prepare':run_prepare(a.root,a.out)
 else:
  if a.packet is None:parser.error('--packet required')
  run_packet(a.root,a.out,a.packet)
