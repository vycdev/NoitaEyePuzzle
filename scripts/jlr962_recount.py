"""Independent final recount; no production solver/generator imports."""
import json,hashlib,math,random,datetime,importlib.util
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'results/joint_longrun_962_20261103';G=R/'generated/formal'
def rd(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def wr(p,x):p.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def run():
 spec=importlib.util.spec_from_file_location('independent962',ROOT/'scripts/jlr962_independent.py');i=importlib.util.module_from_spec(spec);spec.loader.exec_module(i)
 packets=[]
 for job in rd(R/'INPUTS.json')['jobs']:
  p=rd(job['input']['path']);t=rd(job['answer']['path']);assert sha(job['input']['path'])==job['input']['sha256'];assert sha(job['answer']['path'])==job['answer']['sha256'];i.geom(p);assert i.physical(t['key'],t['source']['pt'])==p['cipher'];i.G=G;i.regenerate_source(p,t)
  generated=i.keyseed(t['source']['seed']+100000)
  assert generated['read']==t['key']['read'] and generated['swaps']==t['key']['swaps']
  if p['id']!='null':
   pr=rd(R/'JOINT_PROTOCOL.json');ix=['plant0','plant1'].index(p['id']);rng=random.Random(pr['naming_seeds'][ix]);aa=rng.randrange(1,83);bb=rng.randrange(83);assert t['key']['D']==[(aa*q+bb)%83 for q in range(83)]
  else:assert t['key']['D']==generated['D']
  assert all(len({sum(t['source']['pt'],[])[v]for v in group})==1 for group in i.groups(p,3));packets.append(dict(id=p['id'],framing18=True,forks36=True,context3=True,physical=True,source_replayed=True))
 outputs=[];forecasts=[];solved=[];forecast_inputs=[]
 for pth in sorted((G/'outputs').glob('*.json')):
  if pth.name.endswith(('.PID.json','.BUILD.json')):continue
  z=rd(pth)
  if 'input'not in z:continue
  ip=z['input']['path'];assert sha(ip)==z['input']['sha256'];p=rd(ip)
  if p.get('forecast'):
   cfg=p['forecast'];assert cfg['seed']//1000000==962;assert cfg['cube_cap']==1
   base=rd(G/'inputs'/f'{p["id"]}.json');assert p['cipher']==base['cipher'] and p['tree']==base['tree'] and p['passages']==base['passages']
   forecast_inputs.append(dict(tag=z['tag'],seed=cfg['seed'],cube_cap=cfg['cube_cap'],expected_sample=random.Random(cfg['seed']).sample(range(83),4),status=z['status'],input_sha256=sha(ip),sealed_output_sha256=sha(pth)))
  row=dict(tag=z['tag'],status=z['status'],sha256=sha(pth),seconds=z['charged_seconds'])
  if z.get('pure4_refutation'):
   d=p['fixed']['D'];req={(d.index(c)-t)%83 for body in p['cipher']for t,c in enumerate(body[:4])};assert sorted(req)==z['required_sites'];assert len(req)>27 or any((v+1)%83 in req for v in req)
  if z['status']=='SAT':
   assert i.physical(z['key'],z['plaintext'])==p['cipher'];flat=sum(z['plaintext'],[]);assert len(flat)==1027;assert all(len({flat[q]for q in group})==1 for group in i.groups(p));assert all(x<0 or x==z['plaintext'][b][t]for b,body in enumerate(p['crib'])for t,x in enumerate(body))
   if p.get('affine_prior'):
    d=z['key']['D'];a=(d[1]-d[0])%83;assert a and all(c==(a*q+d[0])%83 for q,c in enumerate(d))
   if 'D' in p.get('fixed',{}):assert z['key']['D']==p['fixed']['D']
   if p.get('fixed',{}).get('actions_partial'):
    for a,permutation in p['fixed']['actions_partial'].items():
     actual=list(range(83))
     for x,y in z['key']['swaps'][int(a)]:actual[x]=y;actual[y]=x
     assert actual==permutation
   name=p['id'];truth=rd(G/'answers'/f'{name}.json');correct=sum(x==y for x,y in zip(flat,sum(truth['source']['pt'],[])));row.update(independent_reencryption=True,correct_characters=correct,total=1027,equivalence_certificate='exact same ciphertext under independently legal recovered key',recovery98=correct>=math.ceil(.98*1027));
   if not z.get('truth_witness_control'):solved.append(row)
  if z['status']=='FORECAST':
   from scipy.stats import t
   sample=z['sample'];n=len(sample);assert 1<=n<=4;assert [v['origin']for v in sample]==random.Random(z['seed']).sample(range(83),4)[:n]
   xs=[v['seconds']for v in sample];avg=math.fsum(xs)/n;sd=math.sqrt(math.fsum((x-avg)**2 for x in xs)/(n-1)) if n>1 else 0;se=sd/math.sqrt(n)*math.sqrt((83-n)/82);build=z['forecast']['build_seconds'];estimate=build+83*avg;upper=build+83*(avg+float(t.ppf(.8,n-1))*se) if n>1 else None;capped=sum(v['status']=='UNKNOWN'for v in sample)
   assert math.isclose(estimate,z['forecast']['estimate_seconds'],rel_tol=1e-10)
   assert (upper is None and z['forecast']['upper80_seconds'] is None) or math.isclose(upper,z['forecast']['upper80_seconds'],rel_tol=1e-10)
   assert capped==z['forecast']['capped'];forecasts.append(dict(tag=z['tag'],sample_count=n,estimate_seconds=estimate,upper80_seconds=upper,capped=capped,reliable_censoring=n==4 and capped/n<=.2,all_inputs_recounted=True))
  outputs.append(row)
 for name in ['ARMS_SEAL.json','WRONG_SEAL.json']:
  if not(R/name).exists():continue
  for x in rd(R/name)['outputs']:assert sha(x['path'])==x['sha256']
 pins=rd(R/'PINS.json')['files'];assert all(sha(ROOT/x['path'] if not Path(x['path']).is_absolute() else x['path'])==x['sha256']for x in pins)
 out=dict(label='PASS',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),packets=packets,outputs=outputs,solved=solved,forecasts=forecasts,forecast_inputs=forecast_inputs,all_historical_pins_preserved=len(pins),Eye_read_hash_fit=False);wr(R/'RECOUNT.json',out);print(json.dumps(dict(label='PASS',outputs=len(outputs),solved=len(solved),forecasts=len(forecasts))))
if __name__=='__main__':run()
