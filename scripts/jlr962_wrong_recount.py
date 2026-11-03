"""Independent naming-sample/count/censored-cost recount; no solver imports."""
import json,random,hashlib,math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'results/joint_longrun_962_20261103';G=R/'generated/formal'
def rd(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
rows=rd(R/'WRONG_NAMINGS.json')['rows'];summaries=[]
for ix,name in enumerate(['plant0','plant1']):
 truth=rd(G/'answers'/f'{name}.json');true=tuple(truth['affine']);sample=random.Random(962200000+ix).sample([(a,b)for a in range(1,83)for b in range(83)if(a,b)!=true],20);rr=sorted((x for x in rows if name in x['tag']),key=lambda x:x['tag']);assert len(rr)==20
 for j,z in enumerate(rr):
  assert sha(z['input']['path'])==z['input']['sha256'];assert sha(z['output']['path'])==z['output']['sha256'];p=rd(z['input']['path']);assert p['wrong_affine']==list(sample[j]);a,b=sample[j];assert p['fixed']['D']==[(a*q+b)%83 for q in range(83)];assert all(x<0 for body in p['crib']for x in body)
  out=rd(z['output']['path']);assert z['status']==out['status']
  if z['status']=='UNSAT':
   assert out.get('pure4_refutation');d=p['fixed']['D'];needed={(d.index(c)-t)%83 for body in p['cipher']for t,c in enumerate(body[:4])};assert any((v+1)%83 in needed for v in needed)
 mean=math.fsum(x['seconds']for x in rr)/20;l=next(x for x in rd(R/'ARMS.json')['rows']if x['tag']=='L_'+name);total=l['seconds']+6805*mean;refuted=[x['seconds']for x in rr if x['status']=='UNSAT'];summaries.append(dict(plant=name,sampled=20,unsat=len(refuted),unknown=sum(x['status']=='UNKNOWN'for x in rr),sat=sum(x['status']=='SAT'for x in rr),refutation_seconds=refuted,mean_observed_wrong_seconds=mean,censored_sweep_proxy_machine_seconds=total,censored_sweep_proxy_wall_hours_two_workers=total/7200,optimistic_48h_throughput_proxy_namings=1+math.floor((48*7200-l['seconds'])/mean),valid_forecast=False,upper80_seconds=None))
(R/'WRONG_RECOUNT.json').write_text(json.dumps(dict(label='PASS',sampled=40,summaries=summaries,caution='Censored plug-ins and optimistic throughput proxies; no calibrated runtime upper bound, population guarantee or FITS claim.'),indent=2)+'\n');print(json.dumps(summaries))
