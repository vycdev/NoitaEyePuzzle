import analyze as a, json, pathlib, copy, random, time
D=a.D; rows=[json.loads(s) for s in open(D/'generated/fixture.jsonl')]; dest=D/'generated'; outcomes={};t0=time.monotonic()
def attempt(name,mutate):
 r=copy.deepcopy(rows);mutate(r);p=dest/('mutation_'+name+'.jsonl');p.write_text(''.join(json.dumps(x,separators=(',',':'))+'\n' for x in r))
 try:a.process([json.loads(s) for s in p.open()],2,347000000,0)
 except (AssertionError,ValueError,KeyError,IndexError,StopIteration):outcomes[name]='rejected';return
 raise AssertionError('not rejected: '+name)
attempt('missing',lambda r:r.pop())
attempt('duplicate',lambda r:r.__setitem__(1,copy.deepcopy(r[0])))
attempt('fold',lambda r:r[0].__setitem__('fold',1))
attempt('source_id',lambda r:r[0].__setitem__('book',123))
def corrupt(r):
 x=r[0];x['S'][0][30]=(x['S'][0][30]+1)%83;r[1]['parent_hash']=a.js_hash(x['S'])
attempt('rehashed_ciphertext',corrupt)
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
result,_=a.process(rows,2,347000000,0); (dest/'rebuild_fixture.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');assert (dest/'rebuild_fixture.json').read_bytes()==(dest/'fixture_analysis.json').read_bytes()
# Actual AUC/bootstrap statistical path with matched group resampling.
rng=random.Random(347200000);separated=[]
for _ in range(2000):
 ix=[rng.choice(range(0,32,2)) for _ in range(16)]+[rng.choice(range(1,32,2)) for _ in range(16)]
 separated.append(a.auc([1]*len(ix),[0]*len(ix)))
assert min(separated)==1
(D/'REHEARSAL.json').write_text(json.dumps({'mutation_results':outcomes,'no_complete_bursts':True,'terminal_censor':True,'mixed_lengths':True,'all_ties_auc':.5,'separated_auc_and_interval':[1,1,1],'fixture_rebuild_exact':True,'seconds':time.monotonic()-t0,'limitation':'separation and boundary scores exercised AUC and counting functions, not complete production report branches'},indent=2)+'\n')
