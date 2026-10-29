import hashlib,json,subprocess
from pathlib import Path
H=Path(__file__).resolve().parent; repo=Path('/Users/vycdev/code/NoitaEyePuzzle-lane5');S=repo/'results/full_partition_scaling_20261029';manifest=json.loads((S/'GENERATED_MANIFEST.json').read_text());m={r['path']:r for r in manifest['files']}
paths=[f'generated/prefix_N{n}_0.tsv' for n in (5,7)]+[f'generated/TC_N{n}_prefix3_{mode}.json' for n in (5,7) for mode in ('Q','M')]+[f'generated/posterior/case{197450000+i}.{ext}' for i in range(0,64,8) for ext in ('input','json','tsv')]
result={}
for rel in paths:
 p=S/rel;raw=p.read_bytes();h=hashlib.sha256(raw).hexdigest();assert h==m[rel]['sha256'] and len(raw)==m[rel]['bytes'];result[rel]={'bytes':len(raw),'sha256':h}
tracked=['PROTOCOL.json','POSTERIOR_PROTOCOL.json','POSTERIOR_SAMPLE_PLAN.json','POSTERIOR_MEMO_AMENDMENT.json','MEMO_EQUIVALENCE.json','GENERATED_MANIFEST.json','TC_PREFIX_N5.json','TC_PREFIX_N7.json']
for f in tracked:
 rel='results/full_partition_scaling_20261029/'+f;raw=(S/f).read_bytes();v=subprocess.check_output(['git','-C',str(repo),'show','HEAD:'+rel]);assert raw==v;result[f]={'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'tracked_HEAD':True}
(H/'AUTHENTICATION.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print('authenticated',len(result),'exact allowlisted files')
