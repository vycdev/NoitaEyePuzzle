from tables886 import *
from controls886 import old_counts
def run():
 checkpoint('pilot_power_before');rows=load('pilot');g=counts(rows);old=old_counts();pr=read(D/'PRICES.json')['K'];write(D/'PILOT_TABLES.json',compact(rows));write(D/'PILOT_COMPARISONS.json',comparisons(g,old))
 ids=sorted(g);arr={}
 for a in ids:
  for lang in ['en','fi']:
   arr[a,lang]=np.array([[r[e]for e in EVENTS]for r in rows if r['id']==a and r['language']==lang],dtype=np.int16)
   assert len(arr[a,lang])==(32 if a.endswith('_NULL')else 64),(a,lang)
 rng=np.random.default_rng(seed('power'));N=2000;labels_count=collections.Counter();total=1024
 for rep in range(N):
  ix={l:rng.integers(0,64,total//2)for l in ['en','fi']};nu={l:rng.integers(0,32,256)for l in ['en','fi']};gg={}
  for a in ids:
   nn=512 if a.endswith('_NULL')else total;zz=sum((arr[a,l][(nu if a.endswith('_NULL')else ix)[l]].sum(axis=0)for l in ['en','fi']))
   gg[a]=dict(n=nn,**{e:int(zz[j])for j,e in enumerate(EVENTS)})
  z=labels(gg,pr,old);labels_count[z['A'],z['B']]+=1
  if rep%500==0:print('POWER',rep,flush=True)
 marg={part:dict(collections.Counter({label:sum(n for z,n in labels_count.items()if z[j]==label)for label in {z[j]for z in labels_count}}))for j,part in enumerate(['A','B'])}
 # Power is whole final-label frequency at the measured joint donor law, with
 # common REF and paired source indices, not a product of marginal tests.
 expected={part:max(v,key=v.get)for part,v in marg.items()};pw={part:v[expected[part]]/N for part,v in marg.items()};passed={part:p>=.8 for part,p in pw.items()}
 out=dict(replicates=N,n=total,null_n=512,measured_pilot_labels=labels(g,pr,old),modal_labels=expected,power=pw,powered=passed,joint_labels={str(k):v for k,v in labels_count.items()},marginal_labels=marg,scope='Language-stratified paired whole-row plug-in bootstrap; common sampled REF, both texts and all arms resampled together; independent own-null index channel. Negative labels contradicted by measured pilot are not stop rules. This is power under the measured donor law, not a near-boundary guarantee.')
 write(D/'POWER.json',out);write(D/'PILOT_VERDICT.json',dict(groups=g,corners=corners(g),labels=labels(g,pr,old)))
 timing=max(read(D/f'PILOT_RUN{s}.json')['seconds']for s in [0,1]);forecast=timing*8*1.15
 write(D/'PRE_MAIN.json',dict(controls=read(D/'CONTROLS.json')['passed'],powered=passed,main_n=1024,null_n=512,forecast_seconds=forecast,proceed=forecast<2400,protocol_sha256=sha(D/'PROTOCOL.md'),code={p.name:sha(p)for p in D.iterdir()if p.suffix in ['.py','.cpp']},main_fresh_namespace=886300000,pilot_namespace=886200000))
 checkpoint('pilot_complete',power=pw,forecast_seconds=forecast,modal_labels=expected)
if __name__=='__main__':run()
