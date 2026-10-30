"""Independent cohort bootstrap differences and exploratory book resampling."""
import os
for n in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS']:os.environ[n]='1'
import pathlib,json,time,datetime,numpy as np
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';p=json.loads((D/'PROTOCOL_733.json').read_text());mt=json.loads((G/'main/tables.json').read_text());nd=json.loads((G/'main/draws.json').read_text());out={};interval=lambda x:np.quantile(x,[.025,.975]).tolist()
for cohort in ('644','707'):
 d=G/('reference_'+cohort);ot=json.loads((d/'tables.json').read_text());od=json.loads((d/'draws.json').read_text());result={}
 for scope in ('full','language:en','language:fi'):
  na=np.array(nd[scope]);oa=np.array(od[scope]);npoint=mt['full'] if scope=='full' else mt['languages'][scope[9:]];opoint=ot['full'] if scope=='full' else ot['languages'][scope[9:]]
  samples=(na[:,0]-na[:,1])-(oa[:,0]-oa[:,1]);result[scope]={'new_minus_reference':npoint['equal_language_book_difference']-opoint['equal_language_book_difference'],'95':interval(samples),'R_arm_95':interval(na[:,0]-oa[:,0]),'K_arm_95':interval(na[:,1]-oa[:,1])}
  # Independently reconstruct every draw by scalar indexing, never paired across cohorts.
  again=[(nd[scope][i][0]-nd[scope][i][1])-(od[scope][i][0]-od[scope][i][1]) for i in range(2000)];assert np.allclose(samples,again,rtol=0,atol=1e-15)
 out[cohort]=result
rng=np.random.default_rng(p['book_resample_seed']);samples=[]
for lang in ('en','fi'):
 by_language={str(j['book']):j['language'] for j in p['main']}
 values=[v['equal_language_book_difference'] for b,v in mt['books'].items() if v['planned'] and by_language[b]==lang]
 a=np.asarray(values);assert len(a)==6;samples.append(a[rng.integers(0,len(a),size=(2000,len(a)))].mean(axis=1))
book={'label':'exploratory book-within-language resampling; purposive books are not a random author sample','95':interval((samples[0]+samples[1])/2)}
(D/'COMPARISONS_733.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'comparisons':out,'book_resampling':book,'note':'separate seeds and old/new draws; intervals including zero do not establish equivalence'},indent=2)+'\n');print(json.dumps(out,indent=2))
