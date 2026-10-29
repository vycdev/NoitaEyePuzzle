import analyze as a,json,collections,pathlib
D=a.D;rows=[json.loads(s) for s in (D/'generated/fixture.jsonl').open()];m=a.validate(rows,32,355000000);counts={}
for f in range(8):
 for arm in a.CAND:
  clean=collections.Counter(x for i in range(32) if (i//2)%8!=f for x in a.recount(m[i,arm,False]['S']))
  leaked=clean+collections.Counter(a.recount(m[2*f,arm,False]['S']))
  assert leaked!=clean
  try:
   assert [leaked[j] for j in range(1,121)]==[clean[j] for j in range(1,121)]
  except AssertionError:counts[f'{f}/{arm}']='rejected'
  else:raise AssertionError('leak accepted')
(D/'FOLD_LEAK_CHECK.json').write_text(json.dumps({'mutated_training_spectra':counts,'method':'independent integer recount rejects adding a held-out group to each fold/candidate training spectrum'},indent=2)+'\n')
