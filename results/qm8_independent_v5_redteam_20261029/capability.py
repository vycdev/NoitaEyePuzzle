import os,sys,json,hashlib
from pathlib import Path
sys.dont_write_bytecode=True
for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS']:os.environ[k]='1'
import numpy as np
from scipy.stats import rankdata
import marginals,independent
p=Path('/Users/vycdev/code/NoitaEyePuzzle-lane4/results/lag_shape_redteam_20261029'); out=Path(__file__).resolve().parent
items=[json.loads(x) for x in (p/'generated/synthetic_pairs.jsonl').open()]; a=[marginals.stats(x['counts'],x['opportunities']) for x in items if x['cohort']=='TB3'][:32];b=[marginals.stats(x['counts'],x['opportunities']) for x in items if x['cohort']=='O3'][:32]
assert len(a)==len(b)==32
sources={'TB3':Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/tc_late_onset_20261029/generated/confirm_packets.jsonl'),'O3':Path('/Users/vycdev/code/NoitaEyePuzzle-lane4/results/marathon12_20261029/generated/confirm_packets.jsonl')}
for kind,source in sources.items():
 records=[json.loads(x) for x in source.open() if json.loads(x)['id']==kind][:32];refs=[x for x in items if x['cohort']==kind][:32];assert len(records)==len(refs)==32
 for packet,ref in zip(records,refs):
  lag,opp=independent.independent_lags(packet['S']);counts=[sum(lag[i:j]) for i,j in marginals.EDGES];op=[sum(opp[i:j]) for i,j in marginals.EDGES];assert packet['trial']==ref['trial'] and counts==ref['counts'] and op==ref['opportunities']
 # Authenticate the packet against the step155 frozen protocol; do not open the Eye table.
 protocol=json.loads((p/'PROTOCOL.json').read_text()); expected=next(z for z in protocol['inputs'] if z['path']==str(source));data=source.read_bytes();assert len(data)==expected['bytes'] and hashlib.sha256(data).hexdigest()==expected['sha256']
manifest=json.loads((p/'GENERATED_MANIFEST.json').read_text());expected=next(z for z in manifest['files'] if Path(z['path']).name=='synthetic_pairs.jsonl');data=(p/'generated/synthetic_pairs.jsonl').read_bytes();assert len(data)==expected['bytes'] and hashlib.sha256(data).hexdigest()==expected['sha256']
rng=np.random.default_rng(15520261029);res=[]
for i,name in enumerate(['F_early','F_late','slope','ratio']):
 left=[x[i] for x in a if x[i] is not None];right=[x[i] for x in b if x[i] is not None];r=rankdata(left+right);n=len(left);center=n*(len(r)+1)/2;obs=abs(sum(r[:n])-center);count=0
 for _ in range(99999):count+=abs(sum(rng.permutation(r)[:n])-center)>=obs-1e-10
 res.append({'name':name,'n': [n,len(right)],'deviation':obs,'p':(1+int(count))/100000})
assert any(x['p']<.01 for x in res)
old=json.loads((p/'PILOT.json').read_text());assert all(x['p']==y['p'] and x['deviation']==y['absolute_rank_deviation'] for x,y in zip(res,old['tests']))
(out/'CAPABILITY.json').write_text(json.dumps({'status':'PASS','fixture':marginals.fixture(),'comparison':res,'input_sha256':hashlib.sha256((p/'generated/synthetic_pairs.jsonl').read_bytes()).hexdigest(),'permutations':99999,'seed':15520261029},indent=2)+'\n')
