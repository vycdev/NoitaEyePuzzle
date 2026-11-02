from parta884 import *
from source884 import source
def catalogue():
 clock('catalogue_counts_before');walk={};words=read(G/'words.json');kw=[]
 for A in (27,30):
  counts=collections.Counter()
  for vx in range(14):
   for vy in range(13):
    if not(vx or vy):continue
    counts[min(A,math.lcm(14//math.gcd(vx,14),13//math.gcd(vy,13)))]+=72
  walk[str(A)]=dict(counts)
 for word in words:kw.append(tuple(tuple(sorted(range(n),key=lambda j:digest([884,'KEYW',word,side,j])))for side,n in [('X',14),('Y',13)]))
 z=dict(H=H,prices={str(A):{a:prices(a,A)for a in ARMS}for A in (27,30)},WALK_distinct_rows=walk,KEYW_parameters=len(words),KEYW_distinct_order_pairs=len(set(kw)),distinct_rows_rules=dict(REF='between1andA; independent occupancy law, all values retained',CL='between1andm; exact occupancy law',CONJ='A: Yorbit13 and Xorbit7or14, combined≥91',KEYW='A: consecutive windows, joint period182',SEED='measured, no unproved image-size claim'))
 write(D/'CATALOGUE.json',z);checkpoint('catalogue_complete',walk_rows=walk,keyword_orders=len(set(kw)))
def fixtures():
 g={a+'_'+t+'/all':dict(n=1024,events=dict(LATE5=0,CMm5=0),median=dict(R=363))for a in ARMS for t in TEXTS}
 for t in TEXTS:g['REF_'+t+'/all']['events']=dict(LATE5=320,CMm5=50)
 base=dict(groups=g,pairs={a+'_'+t:dict(p=1.)for a in ARMS for t in TEXTS},bounds={a+'_'+t:dict(p=1.)for a in ARMS for t in TEXTS})
 out=[]
 for label,flags,arm in [('FAILED_CONTROL',dict(controls=False),None),('INCOMPLETE',dict(complete=False),None),('UNPOWERED',dict(powered=False),None),('ONE_ROW_HOLDS',{},'CL1'),('RECIPE_HOLDS',{},'CONJ'),('CLASSES_HOLD',{},'CL3'),('ROWS_NEEDED',{},None),('SCHEDULE_MIXED',{},None)]:
  z=copy.deepcopy(base)
  if arm:z['groups'][arm+'_SB3L/all']['events']=dict(LATE5=200,CMm5=40);z['pairs'][arm+'_SB3L']['p']=1e-6
  if label=='ROWS_NEEDED':
   for a in ARMS[1:-1]:
    for t in TEXTS:z['bounds'][a+'_'+t]['p']=1e-6
  assert decide(z,**flags)==label;out.append(dict(expected=label,flags=flags,input=z,actual=decide(z,**flags)))
 # SEED alone appears to hold: it still cannot enter a recipe branch.
 z=copy.deepcopy(base);z['groups']['SEED_SB3L/all']['events']=dict(LATE5=320,CMm5=50);z['pairs']['SEED_SB3L']['p']=1e-8
 assert decide(z)=='SCHEDULE_MIXED';out.append(dict(expected='SCHEDULE_MIXED',input=z,actual=decide(z),seed_only=True))
 write(D/'A_LABEL_FIXTURES.json',out)
def controls():
 clock('a_controls_before',stage_limit_s=1200);tic=time.monotonic();rounds=[]
 for arm in ARMS:
  for j in range(128):
   A=27 if j%2==0 else 30;seed=884030000+j;k=schedule(arm,basekey(884000000000+seed,A),seed)
   rng=random.Random(seed);pt=[[rng.randrange(A)for _ in range(n)]for n in L];ct=encode(k,pt)
   assert decode(ct,k)==pt;assert[PH.encrypt(k,b)for b in pt]==ct;assert all(x!=y for b in ct for x,y in zip(b,b[1:]));PH.legal(k)
   rounds.append(dict(arm=arm,seed=seed,A=A,characters=1027,independent_roundtrip=True,physical=True,doubles=0))
  print('ROUNDTRIPS',arm,flush=True)
 ps=[]
 for j in range(4):
  for text in TEXTS:
   s=source(884040000+j,j,text)
   for a in ARMS:ps.append(packet(s,a,'controls'))
 # Real-path baseline and one independently generated own null per cell.
 for p in ps[:16]:ps.append(ownnull(p))
 good=finalize(ps);assert good['label']!='FAILED_CONTROL';write(G/'a_control_packets.json',ps)
 faults=[];p=next(p for p in ps if p['arm']=='CL3'and not p['control'])
 def test(name,mutate):
  q=copy.deepcopy(p);mutate(q);r=finalize([q]);assert r['label']=='FAILED_CONTROL',(name,r['label']);faults.append(dict(fault=name,error=r['error'],label=r['label']));write(G/'faults'/(name+'.json'),q)
 test('overlap',lambda q:q['key']['swaps'][0].__setitem__(1,q['key']['swaps'][0][0]))
 test('wrong_pool',lambda q:q['key']['swaps'][0][0].__setitem__(0,q['key']['Y'][0]))
 test('text_reader',lambda q:q['key'].__setitem__('sampler_reads_text',True))
 test('shifted_letter',lambda q:q.__setitem__('shift_error',1))
 test('class_mod_m_plus_1',lambda q:q['key']['swaps'].__setitem__(3,q['key']['swaps'][1]))
 test('seed_reseed_per_packet',lambda q:q.__setitem__('row_seed',q['row_seed']+1))
 test('fixed_naming',lambda q:q.__setitem__('S',encode(q['key'],q['pt'],False)))
 test('price_missing_parameter',lambda q:q['price'].__setitem__('origin',0))
 test('capped_closures',lambda q:q['row'].__setitem__('closures',max(0,q['row']['closures']-1)))
 test('shared_reference_fixed',lambda q:q.update(below_half_call=True,reference_treatment='fixed'))
 test('seed_as_recipe',lambda q:q.__setitem__('claimed_label','RECIPE_HOLDS'))
 # Functional canary: same seed changes when a text-reading sampler is given another text.
 def faulty_sampler(pt):return schedule('REF',basekey(88413),sum(map(sum,pt)))
 assert faulty_sampler([[0]])!=faulty_sampler([[1]])
 fixtures();write(D/'A_CONTROLS.json',dict(passed=True,roundtrips=rounds,full_path_packets=len(ps),faults=faults,label_fixture_count=9,seconds=time.monotonic()-tic));checkpoint('a_controls_complete',seconds=time.monotonic()-tic,passed=True)
def run(stage,n):
 clock('a_'+stage+'_before',stage_limit_s=900 if stage=='pilot'else 2400);tic=time.monotonic();folder=G/('a_'+stage);folder.mkdir(exist_ok=True);base=884100000 if stage=='pilot'else 884200000;nn=64 if stage=='pilot'else 512;accepted=attempted=0;dropped=[]
 with(folder/'packets.jsonl').open('x')as pf,(folder/'rows.jsonl').open('x')as rf:
  while accepted<n:
   trial=base+attempted;index=accepted;attempted+=1
   try:ss={t:source(trial,index,t)for t in TEXTS}
   except ValueError as e:
    if str(e)!='no24':raise
    dropped.append(trial);continue
   for text,s in ss.items():
    for arm in ARMS:
     p=packet(s,arm,stage);validate(p);pf.write(canon(p)+'\n');rf.write(canon(flatrow(p))+'\n')
     if arm!='REF'and accepted<nn:
      q=ownnull(p);validate(q);pf.write(canon(q)+'\n');rf.write(canon(flatrow(q))+'\n')
   accepted+=1
   if accepted%16==0:print('A_PROGRESS',stage,accepted,round(time.monotonic()-tic,2),flush=True);pf.flush();rf.flush()
   assert time.monotonic()-tic<(900 if stage=='pilot'else 2400),'PartA stage time limit'
 rs=list(lines(folder/'rows.jsonl'));z=primitives(rs);write(D/('A_'+stage.upper()+'.json'),z);write(D/('A_'+stage.upper()+'_RUN.json'),dict(n=n,null_n=nn,seconds=time.monotonic()-tic,rejected_source_trials=dropped));checkpoint('a_'+stage+'_data_complete',seconds=time.monotonic()-tic,n=n)
if __name__=='__main__':
 if sys.argv[1]=='catalogue':catalogue()
 elif sys.argv[1]=='controls':controls()
 else:run(sys.argv[1],int(sys.argv[2]))
