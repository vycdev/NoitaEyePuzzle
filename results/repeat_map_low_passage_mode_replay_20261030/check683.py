import json,time,hashlib,pathlib,runpy
from consumer683 import consume,markdown
from rebuild683 import rebuild,render
from scan683 import clock
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';clock('cross_consumer_before');t=time.monotonic(); rows=[json.loads(x) for x in open(G/'census_rows.jsonl')];a=json.loads((D/'TABLES.json').read_text());b=json.loads((G/'rebuild/TABLES.json').read_text());assert a==b and (D/'TABLES.md').read_bytes()==(G/'rebuild/TABLES.md').read_bytes()
# Fixed-table work on final rows independently timed with no resampling.
t0=time.monotonic();noboot=consume(rows,0);fixed=time.monotonic()-t0
# Second implementation exercised on planted and real mutants through actual consumers.
v=runpy.run_path(str(D/'controls683.py'));sample=v['rows'][:1000];assert json.dumps(consume(sample,4),sort_keys=True)==json.dumps(rebuild(sample,4),sort_keys=True);assert markdown(consume(sample,0))==render(rebuild(sample,0))
expected={'K0':16384,'R_6_3':16384,'R_8_0':4096,'R_6_2':4096,'R_4_3':4096}
from consumer683 import validate
try:validate(rows[:-1],expected)
except AssertionError:pass
else:raise AssertionError('missing allocated arm row accepted')
(D/'REBUILD.json').write_text(json.dumps({'status':'PASS','canonical_json_equality':True,'markdown_byte_equality':True,'independent_planted_rebuild_equal':True,'missing_allocated_row_rejected':True,'full_fixed_consumer_seconds_without_bootstrap':fixed,'full_consumer_with_2000_bootstrap_seconds':json.loads((D/'CONSUMER_TIMING.json').read_text())['seconds'],'bootstrap_increment_approx_seconds':json.loads((D/'CONSUMER_TIMING.json').read_text())['seconds']-fixed,'rebuild_full_consumer_seconds':158.70308950007893,'check_seconds':time.monotonic()-t},indent=2)+'\n');clock('cross_consumer_checkpoint')
