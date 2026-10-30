import json,pathlib,subprocess,os,time
from route453 import GEN,HERE,build,attach,audit,dump,pin,report
out=GEN/'rebuild_full'; rows=json.loads((GEN/'full_selectors.json').read_text()); refs={r['trial']:r for r in map(json.loads,(out/'source.jsonl').read_text().splitlines())}
for q in rows:
 z=refs[q['trial']]; assert q['pt']==z['pt'] and q['edits']==z['edits'] and q['source_attempts']==z['structural_attempts'] and q['book']==z['book']
new=build(rows,out/'physical.json'); dump(out/'input.json',new)
subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(HERE/'detect453.cjs'),str(out/'input.json'),str(out/'H.json')],check=True,env={**os.environ,'UV_THREADPOOL_SIZE':'1'})
new=attach(new,json.loads((out/'H.json').read_text()));audit(new,rows,[(q['id'],q['trial']) for q in rows]);dump(out/'scored.json',new);(out/'report.md').write_text(report(new))
assert (out/'source.jsonl').read_bytes()==(GEN/'source_all.jsonl').read_bytes()
assert new==json.loads((GEN/'full_scored.json').read_text())
assert (out/'physical.json').read_bytes()==(GEN/'full_physical.json').read_bytes()
assert (out/'H.json').read_bytes()==(GEN/'full_H.json').read_bytes()
assert (out/'report.md').read_bytes()==(GEN/'full_report.md').read_bytes()
dump(HERE/'REBUILD.json',dict(records=len(new),source='byte identical',physical='byte identical',detector='byte identical',scored='equal',numerical_report='byte identical',shared_components='source factory, detector, graph/scalar counter'))
print('empty rebuild',len(new),'PASS')
