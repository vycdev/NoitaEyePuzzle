from finnish_gate925_rule import *
checkpoint('stage0_replay_before');t=time.monotonic()
freeze=read(ROOT/'results/small_key_longjob2_20261102/READABILITY_V31_A30_FREEZE.json');rule=freeze['rule'];stored=[json.loads(x) for x in (G/'old_heldout31.jsonl').read_text().splitlines()]
reject=[x for x in stored if x['kind']=='NATURAL' and not x['accepted']];assert len(reject)==17
selected=reject+[x for x in stored if not (x['kind']=='NATURAL' and not x['accepted'])][:47]
rows=[];maxerr=0.
def numbers(x):
 if isinstance(x,dict):return [z for k,v in sorted(x.items()) for z in numbers(v)]
 return [float(x)]
for row in selected:
 f=features31(row['plaintext']);a=accepts31(f,rule);assert a==row['accepted']
 e=max(abs(x-y) for x,y in zip(numbers(f),numbers(row['features'])));assert e<1e-7;maxerr=max(maxerr,e)
 rows.append(dict(kind=row['kind'],index=row['index'],seed=row['seed'],accepted=a,features_difference=e))
write(R/'REPLAY.json',dict(label='PASS',rows=rows,replayed=64,all_17_Juha_rejections_included=True,maximum_feature_difference=maxerr,source_sha256=sha(G/'old_heldout31.jsonl'),seconds=time.monotonic()-t))
charge('stage0_replay',time.monotonic()-t);checkpoint('stage0_complete',replayed=64,maxerr=maxerr)
