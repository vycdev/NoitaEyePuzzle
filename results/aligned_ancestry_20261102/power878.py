from common878 import *
import decision878 as DEC
from controls878 import reach
from study878 import flags
import numpy as np
from scipy.stats import beta

def run():
 clock('off_dose_control_before')
 import importlib,sites878 as Sites,copy
 importlib.reload(Sites)
 # A legal, actually over-dose plan must be ungraded by the same classifier
 # used by the128-plan census, then reach the ordered anatomy label.
 plans=read(D/'PLANS.json');pilot_rows=list(DEC.stream(G/'pilot/rows.jsonl'))
 for cell,saved in plans['cells'].items():
  bb=[read(G/'plans'/f'{cell}_{i}.json')['anatomy']['forced_bins']for i in range(128)]
  assert Sites.dose_classification(bb,plans['target'])==saved
 bad=Sites.OLD.build('BIN',878499999)
 status=Sites.dose_classification([bad['anatomy']['forced_bins']]*128,plans['target'])
 assert status['status']=='NOT_MATCHED'
 mm=copy.deepcopy(plans['cells']);mm['RUN_M']=status;mm['SUM_M']=status
 final=DEC.anatomy(pilot_rows,mm)['label'];assert final=='ANATOMY_NOT_MATCHED'
 write(D/'OFF_DOSE_CONTROL.json',dict(status='PASS',legal_overdose=bad['anatomy']['forced_bins'],dose_classification=status,final_label=final,actual_plan_census_rebuilt=True))
 checkpoint('off_dose_control_complete',final_label=final)
 clock('power_before');start=time.monotonic();rows=list(DEC.stream(G/'pilot/rows.jsonl'));groups={c:sorted([r for r in rows if r['cell']==c],key=lambda r:r['index'])for c in {r['cell']for r in rows}};match=read(D/'PLANS.json')['cells'];sf=flags();qualified={f for f,x in read(D/'SELECTION.json').items()if x['qualified']};reachable=bool(qualified)and reach([r for r in rows if r['law']in qualified and not r['cell'].endswith('_NULL')and r['machine']=='I_ARC'])
 reach_table={c:dict(k=sum(r['S2']>=45 for r in rr),n=len(rr),rate=sum(r['S2']>=45 for r in rr)/len(rr))for c,rr in groups.items()if c in ['C1__I_ARC','G3L__I_ARC']}
 # Plugin whole-rule replicates share trial-index draws across all paired cells.
 rng=np.random.default_rng(seed('power'));N=1000;anat=collections.Counter();law=collections.Counter();nullw=collections.Counter()
 for iteration in range(N):
  idx=rng.integers(0,128,size=1024);sample=[]
  for c,gg in groups.items():
   size=512 if c.endswith('_NULL')or c.split('__')[0]in ['BIN_M','RUN_M','PAIR_M','SUM_M']else 1024
   for i,j in enumerate(idx[:size]):
    r=gg[j];sample.append(dict(cell=c,index=i,law=r['law'],machine=r['machine'],S2=r['S2'],LATE5=r['LATE5'],CMm5=r['CMm5']))
  anat[DEC.anatomy(sample,match)['label']]+=1
  # Apply real best-machine selection before own-null inference.
  winners={l:max(['I_ARC','K0P'],key=lambda m:(sum(r['CMm5']for r in sample if r['cell']==l+'__'+m),sum(r['LATE5']for r in sample if r['cell']==l+'__'+m),m))for l in ['C1','G3L']}
  sample=[r for r in sample if not r['cell'].endswith('_NULL')or r['machine']==winners[r['law']]]
  law[DEC.verdict(sample,dict(powered=True,reachable=reachable),sf)]+=1
 expected_a=max(anat,key=anat.get);expected_l=max(law,key=law.get)
 def receipt(counter,expected):
  k=counter[expected];return dict(expected=expected,counts=dict(counter),n=N,power=k/N,lower95=float(beta.ppf(.025,k,N-k+1))if k else 0)
 pa=receipt(anat,expected_a);pl=receipt(law,expected_l);passed=pa['power']>=.8 and pl['power']>=.8
 out=dict(pass_=passed,reachable=reachable,qualified_settings=sorted(qualified),reach_gate_reason='No MAPW-qualified selection' if not qualified else 'Selected-law pilot S2 threshold',reachability=reach_table,anatomy=pa,law=pl,method='Paired128 pilot row empirical plugin,1024/512 target; fixed source confirmation flags and selected settings; matched plan statuses fixed; full best-cell null selection and ordered rule. Forecast conditional on observed confirmation qualification. All other labels have measured zero/near-zero support and are not injected alternatives.',seconds=time.monotonic()-start)
 out['pass']=passed;write(D/'POWER.json',out);checkpoint('power_complete',**out)
if __name__=='__main__':run()
