from runtime885 import *
from decision885 import *
clock('power_before');sel=read(D/'SELECTION.json')['selected'];maps=read(D/'CENSUS.json');rows=[json.loads(l)for l in(G/'pilot/rows.jsonl').open()];surv=[];reach={}
for law in sel:
 reach[law]={m:rate([r for r in rows if r['cell']==law+'__'+m],'S2_band')for m in ['I_ARC','K_N1']}
 # Task reach is S2>=45, without the upper bound.
 reach[law]={m:sum(r['S2']>=45 for r in rows if r['cell']==law+'__'+m)/128 for m in ['I_ARC','K_N1']}
 if max(reach[law].values())>=.1:surv.append(law)
if not surv:
 write(D/'POWER.json',dict(passed=True,surviving=[],reach=reach,label='CANNOT_REACH'));checkpoint('power_complete',label='CANNOT_REACH');sys.exit()
rng=np.random.default_rng(885910000);groups={c:sorted([r for r in rows if r['cell']==c],key=lambda r:r['index'])for c in {r['cell']for r in rows}};counts=collections.Counter()
# Preserve trial-index pairing across all laws, machines and controls, with the
# same EN/FI/book phase rotation in every resample.
for rep in range(1000):
 indices=[]
 for j in range(1024):
  phase=j%8;ids=list(range(phase,128,8));indices.append(ids[int(rng.integers(len(ids)))])
 simulated=[]
 for cell,rs in groups.items():
  if not(cell.startswith('REAL__')or any(cell.startswith(l+'__')for l in surv)):continue
  nn=512 if cell.endswith('_NULL')or cell.endswith('_UNALIGN')else 1024
  for j,i in enumerate(indices[:nn]):
   r=rs[i];simulated.append(dict(cell=cell,index=j,LATE5=r['LATE5'],MAPW=r['MAPW'],joint_map_late=r['joint_map_late']))
 counts[decide(dict(selected=surv),parts(simulated,maps,surv))]+=1
modal,n=counts.most_common(1)[0];power=n/1000;write(D/'POWER.json',dict(passed=power>=.8,surviving=surv,reach=reach,label=modal,power=power,counts=dict(counts),n=1000,method='paired phase-stratified whole-rule plug-in label stability; conditional on census map'))
checkpoint('power_complete',power=power,label=modal,passed=power>=.8)
