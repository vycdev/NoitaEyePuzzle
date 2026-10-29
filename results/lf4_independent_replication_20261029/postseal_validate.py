"""Post-seal JSON numeric-key adapter; does not change frozen estimands or records."""
import json as standard,hashlib,random,copy,datetime
from pathlib import Path
import pipeline
from study import clock,geometry,enrich,sha
from pilot import stage
from counts import check
O=Path(__file__).resolve().parent;G=O/'generated'
class NumericHistogramLoader:
 def __getattr__(self,name):return getattr(standard,name)
 def loads(self,s,**kw):
  def hook(obj):
   if 'run_histogram' in obj:obj['run_histogram']={int(k):v for k,v in obj['run_histogram'].items()}
   return obj
  return standard.loads(s,object_hook=hook,**kw)
# A JSON object cannot preserve integer key types. Restore only the declared
# run histogram keys before handing records to the unchanged frozen validator.
pipeline.json=NumericHistogramLoader()

def fixture():
 r=random.Random(305000251);a=[]
 for t in range(70):
  v=r.randrange(83)
  while a and v==a[-1]:v=r.randrange(83)
  a.append(v)
 b=a[:24]
 for t in range(24,70):
  v=a[t] if t in (25,26) or 30<=t<43 else (a[t]+17)%83
  if t not in (25,26) and not 30<=t<43:
   while v in (b[-1],a[t],a[t+1] if t+1<70 else -1):v=(v+1)%83
  assert v!=b[-1];b.append(v)
 rest=[]
 for _ in range(7):
  seq=[]
  while len(seq)<70:
   v=r.randrange(83)
   if (not seq and v in [a[0]]+[s[0] for s in rest]) or (seq and v==seq[-1]):continue
   seq.append(v)
  rest.append(seq)
 S=[a,b,*rest];assert check(S)['run_histogram']=={2:1,13:1}
 trial=305000251;return {'trial':trial,'language':'en' if trial%9<3 else 'fi','arms':{'LF4':{'S':S},'K0':{'S':S}}}

def test_adapter():
 path=G/'tmp'/'postseal_fixture.jsonl';data=fixture();pipeline.create([data],path,False)
 expected=[(data['trial'],a,False) for a in ('LF4','K0')];r=pipeline.report(path,expected);assert r['signs']['ties']==1
 lines=path.read_text().splitlines();row=pipeline.json.loads(lines[0])['row'];row['metrics']['returns']['S2']+=1
 corrupted=[standard.dumps(pipeline.seal(row)),*lines[1:]];bad=G/'tmp'/'postseal_corrupt.jsonl';rejected=[]
 for name,arr in [('valid_hash_semantic',corrupted),('missing',lines[:-1]),('duplicate',lines+[lines[0]])]:
  bad.write_text('\n'.join(arr)+'\n')
  try:pipeline.report(bad,expected)
  except ValueError:rejected.append(name)
  else:raise AssertionError(name)
 return {'mixed_numeric_histogram_keys':[2,13],'report_ok':True,'rejected':rejected}

def main():
 clock('postseal_adapter_precheck',reserve=1200)
 seal=standard.loads((O/'CLOSED_SEAL.json').read_text());assert sha(G/'main_closed.jsonl')['sha256']==seal['closed']['sha256'];assert sha(G/'main.jsonl')['sha256']==seal['raw']['sha256']
 test=test_adapter();assert len(test['rejected'])==3
 (O/'POSTSEAL_VALIDATOR_CONTROL.json').write_text(standard.dumps(test,indent=2)+'\n')
 protocol=standard.loads((O/'STUDY_SEAL.json').read_text());ids=protocol['main_ids'];expected=[(t,a,c) for t in ids for a in ('LF4','K0','TB3') for c in (False,True)]
 closed=G/'main_closed.jsonl'; rows=pipeline.validate(closed,expected)
 result=enrich({'cells':pipeline.summarize(rows),'signs':pipeline.signs(rows)},rows)
 (O/'MAIN.json').write_text(standard.dumps(result,indent=2,allow_nan=False)+'\n');clock('repaired_inference_complete',reserve=1200)
 groups=[standard.loads(s) for s in (G/'main.jsonl').read_text().splitlines()];lookup={g['trial']:g for g in groups}
 replay=stage('replay',0,8,ids=protocol['replay_ids']);assert all(g==lookup[g['trial']] for g in replay);geometry(replay);clock('eight_replay_complete',reserve=1200)
 clean=G/'clean';clean.mkdir(exist_ok=False); rows2=pipeline.validate(closed,expected);again=enrich({'cells':pipeline.summarize(rows2),'signs':pipeline.signs(rows2)},rows2);assert pipeline.canon(result)==pipeline.canon(again);(clean/'main.json').write_bytes(pipeline.canon(again))
 out={'records':len(rows),'original_packets':192,'null_packets':192,'original_characters':192*1027,'physical_roundtrips':'both independent encoders and decoders per original during generation','null_invariants':'fixed prefix/fork, common block permutation, exact body histograms, no doubles','replay_ids':protocol['replay_ids'],'replay_exact':True,'clean_tables_equal':True,'clean_sha256':sha(clean/'main.json')['sha256'],'closed_sha256':sha(closed)['sha256'],'postseal_validator_adapter':'restores integer run histogram keys on JSON loading; frozen original files and estimands unchanged'}
 (O/'VALIDATION.json').write_text(standard.dumps(out,indent=2)+'\n');clock('validation_complete');print(standard.dumps({'decision':result['decision'],'signs':result['signs']},indent=2),flush=True)
if __name__=='__main__':main()
