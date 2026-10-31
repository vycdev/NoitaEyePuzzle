print('781_POWER_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common781 import *
from decision781 import finalize,write_ledger
from scipy.stats import binom
def run():
 clock('stage5_power_before');st=state();selected=[a['law'] for a in read(D/'MENU.json')['selected']];assert not st['killed'];n=3072;nulls=1536
 # Every count boundary is evaluated by the actual sealed-state finalizer.
 fixture=dict(st,complete=True,controls_done=True,failed_control=False,instrument=True,source_failure_rates={},no_value_rates={},powered=True,no_eligible=False,killed=False);f=G/'power_boundary';write_ledger(f,fixture);boundary=[]
 for total in range(n+1):
  threshold=next((w for w in range(total//2,total+1) if float(binom.sf(w-1,total,.5))<.01),None)
  for w in sorted({x for x in [threshold,threshold-1 if threshold is not None else None] if x is not None and 0<=x<=total}):
   p=float(binom.sf(w-1,total,.5));z=dict(stage='fixture',rows=n,null_CMm5=0,null_p=p,baseline_p=p,shape={k:False for k in ['R95','J95','M95','E8','Omega','confinement']});label=finalize(z,f);assert (label=='PARTIAL')==(p<.01);boundary.append([total,w,label])
 # There can be no PARTIAL result when an earlier source branch always fires.
 # Exercise that branch through the actual production finalizer for each named
 # planning point, rather than silently assuming it away as a fixture default.
 points=[];folder=G/'power_actual_state';observed=dict(st,complete=True,powered=True);write_ledger(folder,observed)
 for cell_rate in [.01,.005]:
  labels=collections.Counter()
  for k in range(2000):
   z=dict(stage='fixture',rows=n,null_CMm5=0,null_p=2**-20,baseline_p=2**-20,shape={key:False for key in ['R95','J95','M95','E8','Omega','confinement']});labels[finalize(z,folder)]+=1
  points.append(dict(cell_rate=cell_rate,baseline_rate=.0005,null_rate=.0002,n=n,nulls=nulls,necessary_matched_corner_at_least7=float(binom.sf(6,nulls,cell_rate)),actual_finalizer_labels=dict(labels),PARTIAL_or_better_power=0.,proof='Even an oracle giving both p values far below.01 and all nonbinding sampled rates cannot bypass observed NO_TEXT. This is an exact branch upper bound, not an independence Monte Carlo estimate.'))
 save('POWER.json',dict(status='DONE',planning_points=points,minimum_favourable_discordances=7,boundary_cases=len(boundary),boundary_hash=digest(boundary),gate=.80,powered=False,branches_before_gate=[dict(branch='FAILED_CONTROL',share=0),dict(branch='INCOMPLETE',share=0),dict(branch='NO_TEXT',share=1),dict(branch='INSTRUMENT_WEAK',share=0),dict(branch='NO_ELIGIBLE_ARM',share=0),dict(branch='KILLED',share=0),dict(branch='NULL_REACHES',share=0)],qualification='Source failures already force NO_TEXT, so requested PARTIAL power is identically0 under this actual law state. The main still runs as the required census.'))
 save('generated/POWER_BOUNDARIES.json',boundary)
 # Use measured corrected-pilot turnaround, charging coordination and all
 # source/control preparation conservatively. Do not substitute778's rate.
 begin=min(read(D/f'STAGE4_REFERENCES_PART{k}.json').get('start_awake',2006.763572) for k in range(2));end=read(D/'STAGE5_CHECKPOINT.json')['clock']['awake_seconds'];measured=end-begin;pilot_rows=sum(read(D/'PILOT_TABLES.json')['row_counts'].values());rate=pilot_rows/measured;blocks=(len(selected)*2+2)*n+len(selected)*2*nulls;forecast=blocks/rate;remaining=12900-(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds();shrink=[]
 if forecast+1200>remaining or forecast>4200:
  selected=selected[:1];shrink.append('one law only');blocks=4*n+2*nulls;forecast=blocks/rate
 if forecast+1200>remaining or forecast>4200:
  n=2048;nulls=1024;shrink.append('all primaries2048 and proportional nulls');blocks=(len(selected)*2+2)*n+len(selected)*2*nulls;forecast=blocks/rate
 assert forecast+1200<=remaining,'time limit prevents minimum2048'
 allocation=dict(n=n,nulls=nulls,laws=selected,primary_cells=[a+'__'+m for a in selected for m in ['K0','R_6_3']],baseline_cells=['BASELINE__K0','BASELINE__R_6_3'],half_EN_half_FI=True,shrink=shrink,blocks=blocks,measured_corrected_pilot_seconds=measured,measured_pilot_rows=pilot_rows,measured_two_worker_blocks_per_second=rate,forecast_seconds=forecast,remaining_research_seconds=remaining,source_and_key_namespace='1784000000+ plus public book residue, disjoint from corrected pilot1783000000+',rule='70minute main allocation; unused earlier minutes remain available. No cell below2048 is complete. Null no-value pairs are removed together and counted, never zeroed.')
 save('MAIN_ALLOCATION.json',allocation);st.update(powered=False,complete=False);seal(st);save('STAGE5_POWER_CHECKPOINT.json',dict(clock=clock('stage5_power_after'),allocation=allocation));print(canon(allocation),flush=True)
if __name__=='__main__':run()
