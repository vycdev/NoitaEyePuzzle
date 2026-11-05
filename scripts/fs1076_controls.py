from fs1076_solver import *
def tiny():
 clock('stage1_controls_before');rows=[]
 for mi,m in enumerate(MODELS):
  rng=random.Random(1074100000+mi);K=sizes(m,7)[0];key=[rng.randrange(K),rng.randrange(K),rng.randrange(7)];pt=[[rng.randrange(3)for _ in range(n)]for n in [13,11]];naming=list(range(7));rng.shuffle(naming)
  rank,_=encode(m,key,pt,n=7,a=3);ct=[[naming[x]for x in row]for row in rank];packet='2\n'+'\n'.join(str(len(r))+' '+' '.join(map(str,r))for r in ct)+'\n'
  oracle=json.loads(subprocess.check_output([str(G/'tiny'),str(mi),'7','3'],input=packet,text=True));expected=collections.Counter()
  for u,v,q,*iv in oracle:
   p=decode_solution(m,ct,dict(key=[u,v,q],inverse=iv),7,3);expected[coreof(p),firstof(p)]+=1
  o,c=solve(m,ct,'tiny_'+m,n=7,a=3,framed=False);actual={(z['core'],v['first']):v['key_count']for z in o['classes']for v in z['variants']}
  assert o['status']=='COMPLETE'and actual==expected,(m,len(actual),len(expected))
  for z in o['classes']:
   assert z['class_size']==sum(v['key_count']for v in z['variants'])
   for v in z['variants']:assert decode_solution(m,ct,v['representative'],7,3)==class_plain(z,v,list(map(len,ct)))
  # Independent supplied-key physical check and three faults per chart.
  rng=random.Random(1076100000+mi);K=sizes(m)[0];key=[rng.randrange(K),rng.randrange(K),rng.randrange(83)];pt=[[rng.randrange(27)for _ in range(n)]for n in L];rank,_=encode(m,key,pt);assert physical(m,key,pt)==rank and literal_decode(m,key,rank)==pt
  wrong=[(key[0]+1)%K,*key[1:]];assert literal_decode(m,wrong,rank)is None
  # A framing-independent uniform packet has wrong public forks, so explicitly
  # test faults through the exact framing predicate, never a family exclusion.
  old=read(ROOT/'results/free_naming_1074_20261105/FREE_PILOT_INPUT1074.json')['entries'][4*mi]
  base=read(ROOT/old['input']['path'])['ciphertext'];bad=copy.deepcopy(base);bad[1][0]=(bad[1][0]+1)%83;o1,c1=solve(m,bad,'fault_open_'+m);assert o1['status']=='STRUCTURE_REJECTED'
  bad=copy.deepcopy(base);bad[0]=bad[0][1:];o2,c2=solve(m,bad,'fault_frame_'+m);assert o2['status']=='STRUCTURE_REJECTED'
  rows.append(dict(model=m,oracle_keys=len(oracle),core_classes=len(o['classes']),exact_text_variants=len(actual),set_and_multiplicity_equal=True,call=c,full_key_characters=sum(L),faults=dict(wrong_opening=c1,wrong_frame=c2,wrong_clock_supplied_key_miss=True)))
 write(R/'CONTROLS1076.json',dict(status='PASS',rows=rows,oracle=pin(ROOT/'scripts/fn1074_tiny.cpp'),all_representatives_literal_decode_reencrypt=True))
 clock('stage1_controls_complete');checkpoint('complete tiny class-set and multiplicity oracles plus faults')
def engineering():
 clock('stage1_engineering_before');old=read(ROOT/'results/free_naming_1074_20261105/FREE_PILOT_INPUT1074.json')['entries'];outs=read(ROOT/'results/free_naming_1074_20261105/FREE_PILOT_OUTPUT1074.json')['outputs'];rows=[]
 for e in old:
  label=f"engineering_{e['model']}_{e['case']}";ct=read(ROOT/e['input']['path'])['ciphertext'];op=G/f'outputs/call_{label}.json'
  if op.exists():
   o=loadout(op);stats=dict(classes=0,exact_texts=0,keys=0)
   for z in o['classes']:stats['classes']+=1;stats['exact_texts']+=len(z['variants']);stats['keys']+=z['class_size']
   c=dict(label=label,model=e['model'],n=83,a=27,cap=CAP,limit=LIMIT,status=o['status'],input=pin(G/f'inputs/call_{label}.txt'),output=pin(op),binary=pin(G/'enum'),**stats,seconds=o['seconds'],recovered_after_transient_interruption=True)
   with(G/'calls.jsonl').open('a')as f:f.write(canon(c)+'\n')
  else:o,c=solve(e['model'],ct,label)
  prev=next(x for x in outs if(x['model'],x['case'],x['kind'])==(e['model'],e['case'],'input'));p=read(ROOT/prev['call']['output']['path'])
  expected=set()
  for s in p['solutions']:
   pt=fast_decode(e['model'],ct,s);expected.add((coreof(pt),firstof(pt)))
  found=set()
  for z in o['classes']:
   for v in z['variants']:
    if(z['core'],v['first'])in expected:found.add((z['core'],v['first']))
  assert found==expected,(e['model'],e['case'],'old prefix omitted')
  if p['status']=='COMPLETE':assert o['status']=='COMPLETE'and c['exact_texts']==len(expected)
  rows.append(dict(model=e['model'],case=e['case'],old_status=p['status'],old_saved_text_variants=len(expected),complete_set_equality_required=p['status']=='COMPLETE',comparison='EQUAL'if c['exact_texts']==len(expected)else'OLD_PREFIX_CONTAINED',call=c,classes=c['classes'],exact_text_variants=c['exact_texts'],enumerated_keys=c['keys']))
  write(R/'ENUM1076.json',dict(rows=rows,engineering_only=True,complete=sum(r['call']['status']=='COMPLETE'for r in rows),no_new_plants=True));print('ENGINEERING',e['model'],e['case'],c['status'],c['classes'],c['keys'],flush=True)
 clock('stage1_complete',complete=sum(r['call']['status']=='COMPLETE'for r in rows));checkpoint('1074 engineering ciphertext class censuses, no new plants')
if __name__=='__main__':globals()[sys.argv[1]]()
