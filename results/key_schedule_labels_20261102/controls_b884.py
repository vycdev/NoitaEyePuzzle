from partb884 import *
def independent_catalogue(p):
 unknown=p['unknown_labels'];slots=[i for i,c in enumerate(p['partial_D'])if c<0];found=set();texts=set();tested=0
 for perm in itertools.permutations(unknown):
  D0=p['partial_D'][:]
  for i,c in zip(slots,perm):D0[i]=c
  k=recovered(p,dict(D=D0));tested+=1
  try:pt=decode(p['cipher'],k)
  except ValueError:continue
  assert[PH.encrypt(k,b)for b in pt]==p['cipher'];found.add(tuple(D0));texts.add(digest(pt))
 return found,texts,tested
def tiny():
 clock('b_build_before',stage_limit_s=2400);tic=time.monotonic();rows=[]
 for j in range(8):
  ell=[4,4,6,6,8,8,8,8][j];rng=random.Random(884430000+j);k=schedule('REF',basekey(884431000+j,6,13),884432000+j)
  pt=[[rng.randrange(6)for _ in range(36 if j<4 else 8)]for _ in range(2)];ct=[PH.encrypt(k,b)for b in pt]
  if j in(1,3):ct[0][-1]=(ct[0][-1]+1)%13
  order=list(range(13));rng.shuffle(order);a=dict(id='tiny'+str(j),trial=j,kind='TINY',language='en',book='tiny',pt=pt,key=k,cipher=ct,unknown_order=order)
  p=packet(a,ell);expected,texts,n=independent_catalogue(p);z=solve(p,60,True);assert z['status']!='UNKNOWN';found={tuple(x)for x in z['all_D']};assert found==expected,(j,len(found),len(expected));assert z['witnesses']==len(expected)
  write(G/'tiny'/(p['id']+'.json'),dict(p=p,z=z,independent_D=sorted(expected)))
  rows.append(dict(id=p['id'],L=ell,permutations=n,witnesses=len(expected),distinct_texts=len(texts),nodes=z['nodes'],seconds=z['seconds'],all_witnesses_retained=True));write(D/'B_TINY.json',dict(passed=True,rows=rows));print('TINY',rows[-1],flush=True)
 write(D/'B_BUILD.json',dict(passed=True,tiny_catalogues=len(rows),seconds=time.monotonic()-tic,arithmetic=dict(raw_cipher=1027*math.log2(83),distinct_nodes=math.log2(83)*918,plaintext=1027*math.log2(27),labels=math.lgamma(84)/math.log(2),caution='distinct-node count918 is planner premise, not an independent-channel or identifiability proof')))
 checkpoint('b_build_complete',seconds=time.monotonic()-tic,witness_counts=[r['witnesses']for r in rows])
def controls():
 clock('b_controls_before',stage_limit_s=900);tic=time.monotonic();a=plant('bcontrol',884450000,0,'PLAIN');p=packet(a,0);z=solve(p,60);good=finalize([(p,z,a)]);assert good['label']!='FAILED_CONTROL'and good['rows'][0]['pass_case'];faults=[]
 def test(name,pmut=None,zmut=None):
  pp=copy.deepcopy(p);zz=copy.deepcopy(z)
  if pmut:pmut(pp)
  if zmut:zmut(zz)
  r=finalize([(pp,zz,a)]);assert r['label']=='FAILED_CONTROL',(name,r);faults.append(dict(fault=name,error=r['error'],label=r['label']));write(G/'b_faults'/(name+'.json'),dict(p=pp,z=zz))
 def wrong_action(pp):
  ps=pp['swaps'][0];ps[0][0],ps[1][0]=ps[1][0],ps[0][0];pp['actions_hash']=digest(pp['swaps'])
 test('wrong_action_false_witness',wrong_action)
 test('supplied_label_leak',lambda pp:pp.update(unknown_labels=[pp['partial_D'][0]],L=1))
 test('decoder_state_leak',zmut=lambda zz:zz.__setitem__('decoder_reads_encoder_state',True))
 test('truncated_body',lambda pp:pp['cipher'][0].pop())
 test('swapped_origin',lambda pp:pp.__setitem__('read',pp['read'][1:]+pp['read'][:1]))
 test('no_reencryption',zmut=lambda zz:zz.__setitem__('skip_reencryption',True))
 fixtures=[]
 for label,unlocks,flags in [('FAILED_CONTROL',dict(GIBBS=0,PLAIN=0),dict(controls=False)),('INCOMPLETE',dict(GIBBS=0,PLAIN=0),dict(complete=False)),('LABELS_OPEN',dict(GIBBS=83,PLAIN=83),{}),('LABELS_PARTIAL',dict(GIBBS=32,PLAIN=64),{}),('LABELS_WALL',dict(GIBBS=0,PLAIN=0),{})]:
  actual=decide(unlocks,**flags);assert actual==label;fixtures.append(dict(expected=label,unlocks=unlocks,flags=flags,actual=actual))
 write(D/'B_LABEL_FIXTURES.json',fixtures);write(D/'B_CONTROLS.json',dict(passed=True,faults=faults,baseline=good['rows'],fixture_count=len(fixtures),seconds=time.monotonic()-tic));checkpoint('b_controls_complete',passed=True,seconds=time.monotonic()-tic)
if __name__=='__main__':
 if sys.argv[1]=='tiny':tiny()
 else:controls()
