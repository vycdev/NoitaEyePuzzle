"""Read saved rows and rebuild published points, draws and rendering."""
import os
for n in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS']:os.environ[n]='1'
import pathlib,json,time,datetime,numpy as np
import rebuild_733 as R,consumer_733 as C,bootstrap_733 as B
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';seed={'pilot':73320261030,'main':73320261030,'reference_644':73320261033,'reference_707':73320261034};out={};start=time.monotonic()
for name in ('pilot','main','reference_644','reference_707'):
 p=G/name;rows=json.loads((p/'rows.json').read_text());jobs=json.loads((p/('jobs.json' if name in ('pilot','main') else 'plan.json')).read_text());ids=json.loads((p/'identities.json').read_text());tab,draws=R.rebuild(rows,jobs,seed[name],ids);assert tab==json.loads((p/'tables.json').read_text());assert draws==json.loads((p/'draws.json').read_text());assert R.render(tab)==(p/'tables.md').read_text()
 if name in ('pilot','main'):
  pairs,_=C.join(rows,jobs,ids);arrays,meta=B.draws(pairs,seed[name],audit=True);saved=np.load(p/'all_draws.npz');assert set(saved.files)==set(arrays)
  for k,a in arrays.items():np.testing.assert_allclose(saved[k],a,rtol=1e-12,atol=1e-10)
 out[name]={'rows':len(rows),'pairs':tab['full']['n'],'all_2000_draws_rebuilt':True,'canonical_json_and_markdown':True,'expanded_primitive_draws':name in ('pilot','main')}
(D/'SERIALIZED_VERIFY_733.json').write_text(json.dumps({'status':'PASS','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'seconds':time.monotonic()-start,'cohorts':out,'qualification':'The independent reporting consumer and the alternate indexed bootstrap summation share source/key and canonical discovery ancestry with the factory, not its measurement reducers.'},indent=2)+'\n');print('serialized rebuild PASS',out)
