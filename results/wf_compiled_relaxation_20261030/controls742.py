from common742 import *
from check742 import *
from verdict742 import *
from controls_b736 import toy_actions

def prepare():
 clock('stage2_prepare_before')
 source=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane13/results/wf_current_corner_map_screen_20261030/generated/main_packets.jsonl')
 other=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030/generated/main/packets.jsonl')
 groups=[];receipts=[]
 for path in [source,other]:
  chosen={'en':[],'fi':[]}
  with path.open() as f:
   for index,line in enumerate(f):
    z=json.loads(line)
    if z['id']!='K0' or z.get('null',False):continue
    lang=z['language']
    if len(chosen[lang])<4:chosen[lang].append((index,z))
    if all(len(v)==4 for v in chosen.values()):break
  assert all(len(v)==4 for v in chosen.values())
  ordered=[chosen[lang][i] for i in range(4) for lang in ['en','fi']]
  groups.append([(path,i,z) for i,z in ordered]);receipts.append({'path':str(path),'sha256':sha(path),'bytes':path.stat().st_size})
 # The first four are exactly 736's K0_0, K0_1, K0_2, K0_3.
 chosen=groups[0][:2]+groups[1][:2]+[x for pair in zip(groups[0][2:],groups[1][2:]) for x in pair]
 blocks=[]
 for i,(p,index,z) in enumerate(chosen):blocks.append({'id':'K0_'+str(i),'kind':'K0','S':z['S'],'source':str(p),'line_index':index,'trial':z['trial'],'language':z['language'],'S_sha256':hashlib.sha256(json.dumps(z['S'],sort_keys=True).encode()).hexdigest()})
 assert len(blocks)==16
 oldblocks=read(G/'pilot_blocks_B.json')
 assert all(blocks[i]['S']==oldblocks[i]['S'] for i in range(4))
 for i in range(8):
  rng=random.Random(742020000+i);S=[]
  for length in LENGTHS:
   s=[rng.randrange(83)]
   for _ in range(length-1):
    a=rng.randrange(82);s.append(a+(a>=s[-1]))
   S.append(s)
  blocks.append({'id':'uniform_'+str(i),'kind':'uniform','S':S,'seed':742020000+i})
 save(G/'blocks.json',blocks);save(D/'SOURCE_RECEIPTS.json',{'sources':receipts,'blocks':[{k:v for k,v in b.items() if k!='S'} for b in blocks]})
 plants=read(G/'plants_B.json')
 assert len(plants)==64
 for ci,cell in enumerate(['WF11','BG00','RF11','DG01','SF10','SL11','CG00','NT01']):
  for li,lang in enumerate(['en','fi']):
   sourceq=groups[0][li][2];A=len(sourceq['key']['read']);rng=random.Random(742000000+ci*2+li);bits=[0 if a<3 else rng.randrange(2) for a in range(A)];deck=list(range(83));rng.shuffle(deck)
   acts=actions({'cell':cell,'A':A});S,_=physical(sourceq['pt'],bits,acts,deck)
   plants.append({'id':'fresh_'+str(742000000+ci*2+li),'cell':cell,'A':A,'S':S,'pins':{'pt':sourceq['pt'],'bits':bits},'deck':deck,'seed':742000000+ci*2+li,'language':lang,'gap':12})
 assert len(plants)==80
 save(G/'plants.json',plants)
 save(D/'CONTROL_PLAN.json',{'fresh_namespace':742000000,'plants':80,'reused_uniform_plants':64,'fresh':16,'languages':{'en':40,'fi':40},'framing':LENGTHS,'source':'pinned 736 64 uniform-deck plants plus 16 new uniform-deck TB3/A+BE3 plants','toy':{'N':11,'A':[3,4],'cells':[x['id'] for x in read(G/'geometry.json')],'words':'all length-four words and every selector tuple; all 11! decks by face-renaming quotient'},'unaided':'one original plant per eight cells, both encoders, 45 seconds each; caps descriptive, legal-key UNSAT FAILED_CONTROL','pinned_native':'one original complete nine-body plant per eight cells, both encoders, 45 seconds each','unsat':'8 full 1027-character blocks; two distinct root children each forced to index0 by gap3','repair_rule':'pre-pilot no-value fixes logged; after first call at most2 no-value fixes, at most2 wrong-value logic fixes; any legal key excluded immediately FAILED_CONTROL; 3 formatting-only repairs'})
 names=[('CP-SAT encoder/compiler/native solver','controls.json'),('CNF encoder/compiler/native solver','controls.json'),('shared pinned 736 reducer and tree adapter','controls.json'),('complete nine-body physical encoding and bit/int extension checker','controls.json'),('toy exhaustive oracle and 736 encoder comparison','controls.json'),('inclusive process call wrapper','controls.json'),('seven real faulty consumers','FAULT_CONTROLS.json'),('gate/futility/joint-status and whole-pilot validator','PIPELINE_CONTROLS.json'),('finalizer every branch and Markdown renderer','PIPELINE_CONTROLS.json'),('application standard loader/gap validator/status adapter','PIPELINE_CONTROLS.json'),('seal verifier/UNSAT replay and empty-directory rebuild adapter','PIPELINE_CONTROLS.json')]
 save(D/'CONTROL_CHECKLIST.json',{'items':[{'name':n,'class':'VERDICT','status':'PLANNED','receipt':r} for n,r in names]+[{'name':'scope transfer table and wider cost forecast','class':'DESCRIPTIVE','status':'PLANNED','receipt':'TRANSFER.json'},{'name':'sizes, anchor and final descriptive tables tables742.py; task report','class':'DESCRIPTIVE','status':'PLANNED','receipt':'TABLES.json'}],'first_pilot_called':False})
 clock('stage2_prepare_checkpoint')

def fault_controls(plants):
 faults=[]
 q=plants[0]
 for fault in ['wrong_composition','reader_off_one','crossing_wrong']:
  wrong,_=physical(q['pins']['pt'],q['pins']['bits'],actions(q),q['deck'],fault)
  assert wrong!=q['S'];faults.append({'fault':fault,'expected':'different full physical ciphertext','caught':True})
 # Single missing boundary pair. Only it is changed, verified against full consumer.
 rng=random.Random(742030000);acts=actions({'cell':'WF11','A':4});found=None
 for _ in range(20000):
  w=[rng.randrange(4) for _ in range(13)];S,ss=physical([w],[0]*4,acts,list(range(83)))
  if ss[0][0]==ss[0][-1] and ss[0].count(ss[0][0])==2:
   S[0][-1]=next(x for x in range(83) if x not in S[0]);found={'cell':'WF11','A':4,'gap':12,'S':S,'pins':{'pt':[w],'bits':[0]*4}};break
 assert found and check(found) is False and check(found,'gap_off_one') is True
 faults.append({'fault':'gap_off_one','expected_correct':False,'wrong':True,'fixture':found})
 q={'cell':'WF11','A':4,'S':[[0],[0]],'pins':{'pt':[[0],[1]],'bits':[0]*4}}
 assert not check(q) and check(q,'opening_sharing_dropped')
 faults.append({'fault':'opening_sharing_dropped','expected_correct':False,'wrong':True,'fixture':q})
 w=[[3,1,3,2]];occ=[[0,0,1,0]];acts=actions({'cell':'WF11','A':4});S,_=physical(w,[0]*4,acts,list(range(83)),occ_bits=occ)
 q={'cell':'WF11','A':4,'S':S,'pins':{'pt':w,'bits':[0]*4}}
 assert not check(q,occ_bits=occ) and check(q,'selector_sharing_dropped',occ)
 faults.append({'fault':'selector_sharing_dropped','expected_correct':False,'wrong':True,'fixture':q,'occurrence_bits':occ})
 acts=toy_actions('BG00',4);found=None
 for w in itertools.product(range(4),repeat=3):
  S,ss=physical([w],[0]*4,acts,list(range(11)))
  if ss[0][0]==ss[0][2]:found=list(w);break
 q={'N':11,'A':4,'actions':acts,'S':[[0,1,2]],'pins':{'pt':[found],'bits':[0]*4}}
 assert not check(q) and check(q,'unequal_dropped')
 faults.append({'fault':'unequal_dropped','expected_correct':False,'wrong':True,'fixture':q})
 save(D/'FAULT_CONTROLS.json',{'status':'PASS','real_faulty_code':True,'faults':faults})

def pipeline_controls():
 from application742 import load_standard,gap_compare,joint_status,seal_eye
 cases=[]
 specs=[('FAILED_CONTROL',{'control_failed':True}),('COMPILED_WEAK',{'pilot_pass':False}),('INTEGRITY_STOP',{'gap_mismatch':True}),('UNKNOWN_CAP',{'eyes':['UNKNOWN']*40}),('ALL_ELIGIBLE_UNSAT',{'eyes':['UNSAT']*40}),('PARTIAL_UNSAT',{'eyes':['UNSAT']+['SAT']*39}),('ALL_SAT',{'eyes':['SAT']*40})]
 for expected,extra in specs:
  path=G/'fixtures'/(expected+'.json');save(path,extra);z=finalizer(read(path));assert z['verdict']==expected;assert expected in render(z);cases.append({'expected':expected,'actual':z})
 for a in STATUSES[:3]:
  for b in STATUSES[:3]:
   es=[{'status':a,'assignment_returned':False}]+([{'status':b,'assignment_returned':False}] if a=='UNSAT' else [])
   if a=='UNSAT' and b=='SAT':
    try:combine(es);assert False
    except ValueError:pass
   else:assert combine(es)==(a if a!='UNSAT' else 'UNSAT' if b=='UNSAT' else 'UNKNOWN')
 for a in STATUSES[:3]:
  for b in STATUSES[:3]:
   es=[{'status':a},{'status':b}]
   if {a,b}=={'SAT','UNSAT'}:
    rejected=False
    try:joint_status(es)
    except ValueError:rejected=True
    assert rejected
   else:assert joint_status(es)==(a if a==b and a in ('SAT','UNSAT') else 'UNKNOWN')
 plan={'L_attempts':[12,24],'cells':CELLS,'jobs':[{'id':'x','kind':'K0'}]};rows=[{'L':L,'id':'x','kind':'K0','cell':c,'status':'NOT_RUN','encoders':[]} for L in [12,24] for c in CELLS]
 assert validate(json.loads(json.dumps(rows)),plan)['status']=='PASS';assert '|12|' in table(rows)
 bad=list(reversed(rows))
 rejected=False
 try:validate(bad,plan)
 except AssertionError:rejected=True
 assert rejected
 for k in [14,15,16]:
  rs=[{'L':12,'kind':'K0','cell':c,'status':'UNSAT' if i<k else 'UNKNOWN'} for i in range(16) for c in CELLS]
  assert gate(rs,12)==(k>=15)
 assert futile([{'L':12,'kind':'K0','cell':'WF11','status':'UNKNOWN'}]*2,12,'WF11')
 # Standard loader runs on a serialized messages-shaped synthetic fixture.
 names=['East1','West1','East2','West2','East3','West3','East4','West4','East5']
 raw={'messages':{n:{'values':[999]+[j,j+1,j]} for j,n in enumerate(names)}}
 f=G/'fixtures'/'messages.json';save(f,raw);S=load_standard(f,names)
 assert S==[[j,j+1,j] for j in range(9)]
 receipt={'gaps':{str(g):sum(s[i]==s[i+g] for s in S for i in range(len(s)-g)) for g in range(2,13)}}
 assert gap_compare(S,receipt)['status']=='PASS'
 receipt['gaps']['2']+=1;assert gap_compare(S,receipt)['status']=='MISMATCH'
 # Rehearse the real empty-directory rebuild, seal validator and UNSAT replay.
 from validation742 import rebuild,verify_seal,replay
 rebuild(rows,plan,G/'fixtures'/'empty_rebuild')
 base=G/'fixtures'/'seal_adapter';save(base/'PILOT_ROWS.json',rows);save(base/'PILOT_PLAN.json',plan);save(base/'call.json',{'status':'UNSAT'})
 seal={'rows_sha256':sha(base/'PILOT_ROWS.json'),'plan_sha256':sha(base/'PILOT_PLAN.json'),'calls':[{'path':'call.json','sha256':sha(base/'call.json')}]};save(base/'seal.json',seal)
 assert verify_seal(base/'seal.json',base)
 save(base/'call.json',{'status':'SAT'})
 rejected=False
 try:verify_seal(base/'seal.json',base)
 except AssertionError:rejected=True
 assert rejected
 ur=read(D/'UNSAT_CONTROLS.json')[0];uq=read(G/'calls'/'proved_unsat_0.input.json');replay(uq,'control_replay',ur['encoders'],10)
 # Exercise the actual Eye seal writer on synthetic serialized rows only.
 eb=G/'fixtures'/'eye_seal_adapter';save(eb/'EYE_ROWS.json',[]);save(eb/'PROTOCOL_C.json',{'synthetic':True});save(eb/'generated/calls/eye_fixture.json',{'status':'SAT'});seal_eye(eb)
 assert verify_seal(eb/'EYE_SEAL.json',eb,'EYE_ROWS.json','PROTOCOL_C.json')
 # Serialize seals and independently detect changed bytes.
 p=G/'fixtures'/'seal.json';save(p,{'a':1});h=sha(p);assert sha(p)==h;save(p,{'a':2});assert sha(p)!=h
 save(D/'PIPELINE_CONTROLS.json',{'status':'PASS','verdicts_in_frozen_order':cases,'gate_exact_binomial':binomial(),'whole_pilot_validator':'accepts complete frozen order, rejects reversed order','standard_loader':True,'gap_match_and_mismatch':True,'seal_corruption_detected':True,'native_process_wrapper':'also exercised by full-size pinned/unaided/UNSAT controls','descriptive_consumers_do_not_gate':True})

def run():
 clock('stage2_controls_before');start=time.monotonic();plants=read(G/'plants.json');rows=[]
 from cp742 import solve as cp
 from cnf742 import solve as cnf
 from cp736 import solve as oldcp
 from cnf736 import solve as oldcnf
 # Every true full-size assignment has an independent extension to both models.
 for q in plants:
  e=witness_extension(q);assert e;rows.append({'id':q['id'],'cell':q['cell'],'language':q['language'],**e})
 save(D/'PLANT_WITNESSES.json',rows)
 # Exhaustive finite-domain witnesses, plus all 15 equality-pattern statuses.
 counts=0;fixtures=[];pinned_calls=0
 patterns=sorted({pattern(w) for w in itertools.product(range(4),repeat=4)})
 for cell in [x['id'] for x in read(G/'geometry.json')]:
  for A in [3,4]:
   acts=toy_actions(cell,A);possible=set()
   for last in ([0] if A==3 else [0,1]):
    bits=[0]*A;bits[-1]=last;deck=list(range(11));random.Random(742040000+A).shuffle(deck)
    for w in itertools.product(range(A),repeat=4):
     pt=[list(w)];S,_=physical(pt,bits,acts,list(range(11)));other,_=physical(pt,bits,acts,deck);assert pattern(S[0])==pattern(other[0]);possible.add(pattern(S[0]))
     q={'N':11,'A':A,'actions':acts,'S':S,'gap':12,'pins':{'pt':pt,'bits':bits}}
     assert witness_extension(q)
     for f in [cp,cnf]:assert f(q,3)['status']=='SAT';pinned_calls+=1
     counts+=1
   for p in patterns:
    q={'N':11,'A':A,'cell':cell,'actions':acts,'S':[list(p)],'gap':12};expected='SAT' if p in possible else 'UNSAT'
    zs=[f(q,5)['status'] for f in [cp,cnf,oldcp,oldcnf]];assert zs==[expected]*4
    fixtures.append({'cell':cell,'A':A,'pattern':p,'brute':expected,'statuses':zs})
 save(D/'TOY_CONTROLS.json',{'status':'PASS','N':11,'A':[3,4],'all_legal_word_selector_checks':counts,'compiled_pinned_calls':pinned_calls,'deck_quotient':'all 11! initial decks by bijective face renaming','pattern_fixtures':fixtures,'solver_order':['new_CP','new_CNF','736_CP','736_CNF']})
 clock('stage2_toy_checkpoint')
 # Full nine-body SAT instruments: pinned first, then no supplied letters/selectors.
 native=[];unaided=[]
 for ci in range(8):
  q=plants[ci*8];q=dict(q,actions=actions(q))
  es=[call(q,'control_pinned_'+str(ci),e,45) for e in ['cp','cnf']]
  assert all(e['status']!='UNSAT' for e in es),'FAILED_CONTROL: legal pinned witness excluded'
  native.append({'id':q['id'],'cell':q['cell'],'encoders':es})
  uq={k:v for k,v in q.items() if k not in ('pins','deck')};es=[call(uq,'control_unaided_'+str(ci),e,45) for e in ['cp','cnf']]
  assert all(e['status']!='UNSAT' for e in es),'FAILED_CONTROL: legal key excluded'
  unaided.append({'id':q['id'],'cell':q['cell'],'encoders':es})
  save(D/'NATIVE_PLANTS.json',{'pinned':native,'unaided':unaided});clock('stage2_native_'+str(ci))
 unsat=[]
 for i in range(8):
  S=json.loads(json.dumps(read(G/'blocks.json')[16+i]['S']))
  S[0][:4]=[0,2,3,0];S[1][:4]=[1,4,5,1]
  for body in S:
   for j in range(1,len(body)):
    if body[j]==body[j-1] and j not in (3,):body[j]=(body[j]+1)%83
  q={'cell':CELLS[i%3],'A':41,'gap':12,'S':S};es=[call(q,'proved_unsat_'+str(i),e,10) for e in ['cp','cnf']]
  assert all(e['status']=='UNSAT' for e in es)
  unsat.append({'id':i,'cell':q['cell'],'proof':'two distinct root edges, each gap3 earlier index0, violates sibling distinctness','encoders':es})
 save(D/'UNSAT_CONTROLS.json',unsat);fault_controls(plants);pipeline_controls()
 summary={'status':'PASS','plants':80,'true_extensions':80,'languages':{'en':40,'fi':40},'toy_word_keys':counts,'toy_status_fixtures':len(fixtures),'pinned_full_size_SAT':sum(all(e['status']=='SAT' for e in r['encoders']) for r in native),'unaided_both_SAT':sum(all(e['status']=='SAT' for e in r['encoders']) for r in unaided),'unaided_statuses':[{ 'cell':r['cell'],'statuses':[e['status'] for e in r['encoders']]} for r in unaided],'unaided_instrument_limitation':sum(all(e['status']=='SAT' for e in r['encoders']) for r in unaided)<8,'hand_proved_UNSAT':8,'faulty_consumers':7,'seconds':time.monotonic()-start}
 save(D/'controls.json',summary)
 checklist=read(D/'CONTROL_CHECKLIST.json')
 for item in checklist['items']:
  if item['class']=='VERDICT':item['status']='DONE';item['receipt_sha256']=sha(D/item['receipt'])
 checklist['status']='ALL_VERDICT_DONE_BEFORE_FIRST_PILOT';save(D/'CONTROL_CHECKLIST.json',checklist)
 clock('stage2_checkpoint')
if __name__=='__main__':{'prepare':prepare,'run':run}[sys.argv[1]]()
