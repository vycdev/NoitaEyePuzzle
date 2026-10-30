import json,time,datetime
from census693 import D,SRC
from analysis693 import tables,render
from bootstrap693 import sample_matrices,intervals
from check_full693 import independent_tables,independent_resamples,independent_intervals,independent_render
import numpy as np
G=D/'generated';start=time.monotonic();rows=[json.loads(s) for s in open(G/'census_rows.jsonl')];jobs=json.load(open(SRC/'jobs.json'))
t=time.monotonic();z=tables(rows,jobs);md=render(z);main=time.monotonic()-t
(G/'SUMMARY.json').write_text(json.dumps(z,sort_keys=True,separators=(',',':'))+'\n');(G/'TABLES.md').write_text(md)
t=time.monotonic();alternative=independent_tables(rows);assert z==alternative;assert render(z)==independent_render(alternative);assert json.dumps(z,sort_keys=True,separators=(',',':'))==json.dumps(alternative,sort_keys=True,separators=(',',':'));checker=time.monotonic()-t
t=time.monotonic();m=sample_matrices(rows);boot=intervals(m);b=time.monotonic()-t
(G/'BOOTSTRAP.json').write_text(json.dumps(boot,sort_keys=True,separators=(',',':'))+'\n')
t=time.monotonic();m2=independent_resamples(rows);assert all(np.array_equal(m[k],m2[k]) for k in m);second=independent_intervals(m2);assert json.dumps(boot,sort_keys=True,separators=(',',':'))==json.dumps(second,sort_keys=True,separators=(',',':'));checkboot=time.monotonic()-t
checkpoint={'status':'PASS','carrier_count':len(rows),'resamples':2000,'seed':69320261030,'independent_tables_and_markdown':'canonical equality','independent_bootstrap':'canonical equality','rounding':'nearest-rank .025/.975 and eight decimal places','seconds':{'production_tables':main,'independent_tables':checker,'bootstrap':b,'independent_bootstrap':checkboot,'total':time.monotonic()-start},'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(D/'SUMMARY_CHECKPOINT.json').write_text(json.dumps(checkpoint,indent=2)+'\n');print(json.dumps(checkpoint))
