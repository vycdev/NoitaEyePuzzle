import sys;sys.dont_write_bytecode=True
from hy1019_batch import *
def main():
 clock('stage0_begin');rows=[]
 def pin(path,expected=None,**kw):
  p=Path(path);h=sha(p);assert expected is None or h==expected,(str(p),h,expected);rows.append(dict(path=str(p),sha256=h,bytes=p.stat().st_size,**kw))
 build=read(PR/'BUILD1013.json');bb=read(PR/'BATCH_BUILD1013.json')
 pin(PG/'engine',build['engine']['binary']);pin(ROOT/'scripts/lg1013_engine.cpp',build['engine']['source']);pin(PG/'batch_engine',bb['binary_sha256']);pin(ROOT/'scripts/lg1013_batch_engine.cpp',bb['source_sha256'])
 for f in ['lg1013_batch.py','lg1013_run.py','lg1013_common.py']:pin(ROOT/'scripts'/f)
 pin(PR/'MODELS1013.json')
 for r in read(PR/'MODELS1013.json')['models']+build['tables']:pin(r['path'],r['sha256'])
 for r in read(PR/'PINS1013.json')['files']:
  if r['path'].endswith(('fn1004_physical.py','nr1010_consumer.cpp','efrt959_nulls.py','EYE_INPUT.json')):pin(ROOT/r['path'],r['sha256'],hash_only=r.get('hash_only',False))
 for r in read(PR/'SUPPLEMENTAL_PINS1013.json')['files']:pin(r['path'],r['sha256'])
 for r in read(PR/'EYE_HELPERS1013.json')['pins']:pin(r['path'],r['sha256'])
 pin(ROOT/'scripts/lg1013_v3.py',read(PR/'EYE_HELPERS1013.json')['readability_source_sha256']);pin(ROOT/'scripts/lg1013_eye_nulls.py',read(PR/'EYE_HELPERS1013.json')['null_wrapper_sha256'])
 for A,prefix in [(27,'0af469af'),(30,'43be8116')]:
  p=PG/f'EYE_MENU_A{A}.json';assert sha(p).startswith(prefix);pin(p)
 write(R/'PINS1019.json',dict(files=rows,eye_packet='hash only, never parsed',start_utc=START.isoformat()))
 summaries=[];comp=[]
 for A,arm,i in [(27,1,3),(30,2,2)]:
  oldname=f'ladder_A{A}_r0_a{arm}_p{i}_plant';p=packet995(PG/f'inputs/{oldname}.in');p.update(cap=60,limit=1)
  with Batch(A,binary=PG/'batch_engine')as b:hs,s=b.solve(f'pin_replay_A{A}',p,arm)
  summaries.append(s);old=[json.loads(z)for z in(PG/f'outputs/{oldname}.jsonl').read_text().splitlines()][:-1];assert hs==old,(hs,old)
  comp.append(dict(A=A,arm=arm,first_witness_equal=True,nodes=hs[0]['nodes_at_emit'],evaluations=hs[0]['evaluations_at_emit'],physical=verify(hs[0],p)is not None))
 seal('STAGE0_SEAL1019.json',summaries);write(R/'STAGE0_REPLAY1019.json',dict(status='PASS',replays=comp));clock('stage0_complete')
if __name__=='__main__':main()
