"""Frozen depth power control and64-null report-only placement; no Eye refit."""
from m63r955_common import *
from m63r955_models import drawkey,encode
from m63r955_source import packet
from m63r955_search import solve,compare
from m63r955_nulls import null904
from m63r955_verify import certcheck
from m63r955_run import account
import numpy as np

def freeze():
 clock('stage2_before_freeze');files={str(p.relative_to(ROOT)):sha(p)for p in [ROOT/'scripts/m63r955_depth.py',ROOT/'scripts/m63r955_nulls.py',ROOT/'scripts/m63r955_search.py',ROOT/'scripts/m63r955_independent.py',ROOT/'scripts/m63r955_models.py']}
 write(R/'DEPTH955.json',dict(statistic='Exact per-body maximum legal extendible physical prefix over WHOLE finite G1/G2 key domain with canonical syntax, independent bodies. Pending trailer may reach full prefix without complete parse.',primary='G1 body5 (zero-based, historical Eye13)',secondary='sum over9 body maxima; historical G1=79, use literal recorded vector rather than prose constant',machines=['G1','G2'],null_law='Unchanged953 block-preserving Eye-parent null904/759 and detector; no added pairs for Eye parent, no reroll.',null_count_per_machine=64,seed_rule='955800000+64*machine_index+i, i=0..63',quantile='95th percentile, linear/type7 interpolation, np.percentile(...,95,method="linear"); upper-tail only if Eye strictly ABOVE percentile. Report (1+#null>=Eye)/65 separately.',reading='DEPTH_UPPER_TAIL if recorded G1 body5 value strictly above its64-null95th percentile, otherwise DEPTH_LIKE_NULLS. Other bodies, G2 and sums are descriptive; no corrected significance or model admission claim.',power_pilot=dict(model='G1',plants=4,nulls_each=8,books=read(R/'REST_FREEZE.json')['books'],source_seed=955200000,key_seed=955210000,null_seed=955220000,seed_rule='plant source/key+case; null+8*case+i',pass_rule='All4 plant primary depths exceed EVERY one of32 null primary depths; likewise for sum. Every plant full-domain complete, all comparisons independently recounted. Otherwise DEPTH_TOO_WEAK and skip64-null Eye-parent run.'),files=files,before_any_depth_null=True,no_eye_refit=True,source_packet=read(R/'PINS.json')['framed_packet_path'],source_sha256=read(R/'PINS.json')['framed_packet_sha256'],historical_eye_results=['results/marathon63_20261103/EYE_G1_RESULT.json','results/marathon63_20261103/EYE_G2_RESULT.json'],eye_access_only_after_pushed_freeze=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
 clock('stage2_freeze_checkpoint')

def power():
 fr=read(R/'DEPTH955.json');pl=fr['power_pilot'];labels=[];certs=[]
 for i,b in enumerate(pl['books']):
  key=drawkey('G1',pl['key_seed']+i);src=packet('G1',b,pl['source_seed']+i,key);ct=encode('G1',key,src['plaintext']);label=f'POWER_{i}';write(G/'inputs'/f'{label}.json',dict(model='G1',ciphertext=ct));labels.append(label)
  write(G/'answers'/f'{label}.json',dict(key=key,source=src))
  for j in range(8):
   null,cert=null904(ct,pl['null_seed']+8*i+j,src['pairs']);assert null is not None;spans=certcheck(ct,null,cert,src['pairs']);name=f'{label}_NULL{j}';write(G/'inputs'/f'{name}.json',dict(model='G1',ciphertext=null));labels.append(name);certs.append(dict(label=name,certificate=cert,independent_spans=spans))
 write(R/'DEPTH_POWER_NULL_CERTIFICATES.json',dict(rows=certs,before_search=True));seals=[];rows=[]
 for name in labels:
  path=G/'outputs'/f'{name}.json';assert not path.exists();out=solve(read(G/'inputs'/f'{name}.json'));write(path,out);seals.append(dict(label=name,sha256=sha(path)))
 write(R/'DEPTH_POWER_OUTPUT_SEAL.json',dict(rows=seals,all_before_evaluation=True))
 for name in labels:
  out=read(G/'outputs'/f'{name}.json');audit=compare(read(G/'inputs'/f'{name}.json'),out);rows.append(dict(label=name,depths=out['depths'],primary=out['depths'][5],secondary=sum(out['depths']),legal=out['legal'],audit=audit))
 plants=[x for x in rows if'NULL'not in x['label']];nulls=[x for x in rows if'NULL'in x['label']];ok=all(min(x[s]for x in plants)>max(x[s]for x in nulls)for s in['primary','secondary'])
 write(R/'DEPTH_POWER_RESULTS.json',dict(label='POWER_PASSES'if ok else'DEPTH_TOO_WEAK',rows=rows,min_plant_primary=min(x['primary']for x in plants),max_null_primary=max(x['primary']for x in nulls),min_plant_sum=min(x['secondary']for x in plants),max_null_sum=max(x['secondary']for x in nulls),no_eye_access=True))
 if not ok:write(R/'DEPTH_RESULTS.json',dict(label='DEPTH_TOO_WEAK',null64_run=False,reason='Predeclared power pilot failed.'))

def placement():
 fr=read(R/'DEPTH955.json');assert read(R/'DEPTH_POWER_RESULTS.json')['label']=='POWER_PASSES';fp=str((R/'DEPTH955.json').relative_to(ROOT));assert subprocess.check_output(['git','show','origin/main:'+fp])==(R/'DEPTH955.json').read_bytes(),'DEPTH_FREEZE_NOT_PUSHED'
 for p,h in fr['files'].items():assert sha(ROOT/p)==h and subprocess.check_output(['git','show','origin/main:'+p])==(ROOT/p).read_bytes()
 assert not(R/'DEPTH_CACHE_READ.json').exists();data=(ROOT/fr['source_packet']).read_bytes();assert hashlib.sha256(data).hexdigest()==fr['source_sha256'];ct=json.loads(data)['ciphertext'];validate_framing(ct);write(G/'inputs/DEPTH_PARENT.json',dict(ciphertext=ct));write(R/'DEPTH_CACHE_READ.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),sha256=hashlib.sha256(data).hexdigest(),new_eye_searches=0))
 results=[]
 for mi,m in enumerate(fr['machines']):
  clock('stage2_before_machine',model=m);certs=[];nrows=[];seals=[]
  for i in range(64):
   seed=955800000+64*mi+i;null,cert=null904(ct,seed);assert null is not None;spans=certcheck(ct,null,cert);name=f'DEPTH_{m}_NULL{i}';inp=dict(model=m,ciphertext=null);write(G/'inputs'/f'{name}.json',inp);certs.append(dict(label=name,certificate=cert,independent_spans=spans));path=G/'outputs'/f'{name}.json';assert not path.exists();out=solve(inp);write(path,out);seals.append(dict(label=name,sha256=sha(path)));audit=compare(inp,out);nrows.append(dict(case=i,seed=seed,depths=out['depths'],sum_depth=sum(out['depths']),legal=out['legal'],admitted=len(out['accepted_indices']),audit=audit))
   if i%8==7:clock('stage2_null_batch_checkpoint',model=m,completed=i+1)
  write(R/f'DEPTH_{m}_NULL_CERTIFICATES.json',dict(rows=certs));write(R/f'DEPTH_{m}_OUTPUT_SEAL.json',dict(rows=seals));write(R/f'DEPTH_{m}_NULL_RESULTS.json',dict(rows=nrows))
  old=read(ROOT/fr['historical_eye_results'][mi]);eye=old['eye_depths'];q=np.percentile([x['depths']for x in nrows],95,axis=0,method='linear').tolist();sumq=float(np.percentile([x['sum_depth']for x in nrows],95,method='linear'))
  results.append(dict(model=m,eye_depths=eye,eye_sum=sum(eye),null95=q,null_sum95=sumq,null_min=np.min([x['depths']for x in nrows],axis=0).tolist(),null_max=np.max([x['depths']for x in nrows],axis=0).tolist(),body5_upper=eye[5]>q[5],sum_upper=sum(eye)>sumq,body5_tail=(1+sum(x['depths'][5]>=eye[5]for x in nrows))/65,sum_tail=(1+sum(x['sum_depth']>=sum(eye)for x in nrows))/65,body5_less=sum(x['depths'][5]<eye[5]for x in nrows),nulls=64,eye_searches=0,historical_eye_result_sha256=sha(ROOT/fr['historical_eye_results'][mi])))
  write(R/'DEPTH_RESULTS.json',dict(label='DEPTH_UPPER_TAIL'if results[0]['body5_upper']else'DEPTH_LIKE_NULLS',rows=results,null64_run=True,eye_refits=0));clock('stage2_machine_checkpoint',model=m)
if __name__=='__main__':
 if sys.argv[1]=='freeze':freeze()
 else:account('depth_'+sys.argv[1],globals()[sys.argv[1]])
