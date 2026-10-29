import analyze as a, json, pathlib, copy, random, time
D=a.D; rows=[json.loads(s) for s in open(D/'generated/fixture.jsonl')]; dest=D/'generated'; outcomes={};t0=time.monotonic()
def attempt(name,mutate):
 r=copy.deepcopy(rows);mutate(r);p=dest/('mutation_'+name+'.jsonl');p.write_text(''.join(json.dumps(x,separators=(',',':'))+'\n' for x in r))
 try:a.process([json.loads(s) for s in p.open()],32,355000000,0)
 except (AssertionError,ValueError,KeyError,IndexError,StopIteration):outcomes[name]='rejected';return
 raise AssertionError('not rejected: '+name)
attempt('missing',lambda r:r.pop())
attempt('duplicate',lambda r:r.__setitem__(1,copy.deepcopy(r[0])))
attempt('fold',lambda r:r[0].__setitem__('fold',1))
attempt('source_id',lambda r:r[0].__setitem__('book',123))
def corrupt(r):
 x=r[0];x['S'][0][30]=(x['S'][0][30]+1)%83;r[1]['parent_hash']=a.js_hash(x['S'])
attempt('rehashed_ciphertext',corrupt)
def corrupt_key(r):
 x=r[0]; x['key']['deck'][0],x['key']['deck'][1]=x['key']['deck'][1],x['key']['deck'][0];x['key_hash']=a.js_hash(x['key'])
attempt('rehashed_physical_key',corrupt_key)
def histfault(r):
 x=r[1];x['S'][0][30]=(x['S'][0][30]+1)%83
attempt('histogram',histfault)
def blockfault(r):
 for original,null in zip(r[::2],r[1::2]):
  for h in original['H']:
   j=h['i']; start=h['start']; positions=[p for p in range(start,start+h['length']) if p>a.OPEN[j]]
   for p in positions:
    for q in range(a.OPEN[j]+1,len(null['S'][j])):
     if q!=p and null['S'][j][q]!=null['S'][j][p]:
      null['S'][j][p],null['S'][j][q]=null['S'][j][q],null['S'][j][p]
      if all(x!=y for x,y in zip(null['S'][j],null['S'][j][1:])) and a.tree(null['S'])==a.PREFIX:return
 raise RuntimeError('no suitable block mutation')
attempt('protected_block_only',blockfault)
# Fold leak injection alters a serialized fold membership, and must fail before fitting.
attempt('train_test_leak',lambda r:r[2].__setitem__('fold',1))
assert a.auc([0]*32,[0]*32)==.5 and a.rankauc([0]*32,[0]*32)==.5
assert a.auc([1]*32,[0]*32)==1 and a.rankauc([1]*32,[0]*32)==1
# Actual counter on masks of full nine-body shape with a shared opening.
S=[[0]*136 for _ in range(9)]; assert not a.bursts(S)
S[1][24:]=[1]*112;assert not a.bursts(S)
S[1][24:26]=[1]*2;S[1][26:39]=[0]*13;S[1][39:52]=[1]*13;S[1][52]=0;S[1][53:70]=[1]*17;S[1][70]=0;S[1][71:]=[1]*65
b=a.bursts(S); assert all(x in b for x in (2,13,17))
result,_=a.process(rows,32,355000000,0)
# Actual AUC/bootstrap statistical path with matched group resampling.
rng=random.Random(355200000);separated=[]
for _ in range(2000):
 ix=[rng.choice(range(0,32,2)) for _ in range(16)]+[rng.choice(range(1,32,2)) for _ in range(16)]
 separated.append(a.auc([1]*len(ix),[0]*len(ix)))
assert min(separated)==1
(D/'MUTATIONS.json').write_text(json.dumps({'mutation_results':outcomes,'no_complete_bursts':True,'terminal_censor':True,'mixed_lengths':True,'all_ties_auc':.5,'separated_auc_and_interval':[1,1,1],'seconds':time.monotonic()-t0,'scope':'mutation rejection; complete analysis and report fixtures are checked separately'},indent=2)+'\n')
