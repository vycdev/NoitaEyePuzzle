"""Serial staged runner. Inputs are selected before ciphertext; all files exclusive."""
import datetime,hashlib,json,os,pathlib,subprocess,sys,time
HERE=pathlib.Path(__file__).resolve().parent;G=HERE/'generated';PY='/Users/vycdev/eyeloop/venv/bin/python';NODE=['node','--single-threaded']; ENV=os.environ.copy();ENV.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',NUMEXPR_NUM_THREADS='1',UV_THREADPOOL_SIZE='1',NODE_OPTIONS='--v8-pool-size=1',PYTHONDONTWRITEBYTECODE='1',NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle',TMPDIR=str(G))
DEADLINE=1793320503 # 2026-10-30 00:35:03 UTC

def check(stage,reserve=1200):
 now=time.time();print(datetime.datetime.now(datetime.timezone.utc).isoformat(),stage,flush=True)
 if now>=DEADLINE-reserve:raise RuntimeError('delivery reserve reached')
def call(args):
 subprocess.run(args,check=True,env=ENV)
def js(script,*args):call(NODE+[str(HERE/script),*map(str,args)])
def py(script,*args):call([PY,'-B',str(HERE/script),*map(str,args)])
def stage(name,ids):
 check(name+' source');d=G/name;d.mkdir();(d/'ids.json').write_text(json.dumps(ids));start=time.monotonic();js('producer.cjs','source',d/'ids.json',d/'sources.jsonl');py('source_audit.py',d/'sources.jsonl',d/'account.jsonl')
 src=[json.loads(line) for line in open(d/'sources.jsonl')];(d/'source_array.json').write_text(json.dumps(src,separators=(',',':'),ensure_ascii=False))
 # Complete source legality is verified for all selected groups before any ciphertext.
 check(name+' encode');js('producer.cjs','encode',d/'source_array.json',d/'packets.jsonl');py('validate_packets.py',d/'sources.jsonl',d/'packets.jsonl',d/'ids.json')
 check(name+' physical');js('physical.cjs',d/'packets.jsonl',d/'physical.jsonl',ids[0],ids[1]);py('measure.py',d/'packets.jsonl',d/'ids.json',d/'measure');py('audit_witness.py',d/'measure/pairs_direct.jsonl',d/'physical.jsonl',d/'ids.json')
 check(name+' sealed streams');
 seal={f:{'sha256':hashlib.sha256((d/f).read_bytes()).hexdigest(),'bytes':(d/f).stat().st_size} for f in ['sources.jsonl','account.jsonl','packets.jsonl','physical.jsonl','measure/pairs_direct.jsonl','measure/pairs_stream.jsonl']};(d/'seal.json').write_text(json.dumps(seal,indent=2)+'\n')
 py('reducer.py',d/'measure/pairs_direct.jsonl',d/'aggregate.json');py('rebuild.py',d/'measure/pairs_stream.jsonl',d/'aggregate.json');py('report.py',d/'aggregate.json',d/'report.md')
 (d/'timing.json').write_text(json.dumps({'seconds':time.monotonic()-start,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}));return d
if __name__=='__main__':
 plan=json.loads((HERE/'PLANNED_RESOLUTION.json').read_text());name=sys.argv[1];ids=plan['pilot_ids'] if name=='pilot' else plan['main_ids'] if name=='main' else [next(i for i in range(321000000,321000020) if i%9<3),next(i for i in range(321000000,321000020) if i%9>=3)];stage(name,ids)
