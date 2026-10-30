from common397 import *
from freeze_frontier397 import baseline
import csv,statistics,math

def main():
 clock('Stage4 before placement with authorized published scalars only')
 published={'E8_max':.227,'S2':66,'floors':{'passages':18,'extras':13,'max_offsets':4,'closures':69,'noncommuting':119,'triangle_support':25}}
 # No Eye overlap arrays or additional Eye lengths are read. L remains an explicit parameter.
 law=read(OUT/'FRONTIER_SEALED.json');c0,cE,cR=law['coefficients'];held=read(OUT/'HELDOUT.json')
 table=[]
 for L in [25,28,30,32,34,40]:
  B=baseline(83,L);target=25/L
  table.append(dict(L=L,required_density=target,exact_overlap_rho_all_history_max=(L-25)/(L-1),necessary_overlap_rho8_max=(L-25)/(L-1),nominal_fitted_rho8_max=(c0+cE*.227-target/B)/-cR,lower15_fitted_rho8_max=(c0+cE*.227-target/(.85*B))/-cR,feasible_in_exact_occupancy=L>=25))
 # Post-test sensitivity only: does the lateness term add visible heldout median accuracy?
 pred=list(csv.DictReader((OUT/'PREDICTIONS.csv').open()));abl=[]
 for arm in [f'TC{k}' for k in range(4,8)]+['AS8','LC8','EQ8','CW8']:
  xx=[x for x in pred if x['arm']==arm]
  observed=statistics.median(float(x['observed']) for x in xx)
  for name,fn in [('B_only',lambda x:baseline(83,int(x['L']))),('drop_E_without_refit',lambda x:baseline(83,int(x['L']))*(c0+cR*float(x['rho8'])))]:
   p=statistics.median(fn(x) for x in xx);abl.append(dict(arm=arm,model=name,relative_error=abs(observed/p-1),hit=abs(observed/p-1)<=.15))
 # Rho8 alone cannot enforce the floor: the periodic-nine example has no local repeats.
 seq=[j%9 for j in range(32)];rho8=sum(seq[t] in seq[max(0,t-8):t] for t in range(1,len(seq)))/(len(seq)-1)
 assert rho8==0 and len(set(seq))==9
 dec=list(csv.DictReader((OUT/'DECOMPOSITION.csv').open()));pooled={}
 for name,selector in [('LF4_step370_main',lambda x:x['study']=='370' and x['stage']=='main' and x['arm']=='LF4'),('autokey_step386_pilot',lambda x:x['study']=='386' and x['arm'] in ['AS8','LC8','EQ8','CW8'])]:
  allx=[x for x in dec if selector(x)];xx=[x for x in allx if x['valid']=='True']
  s=statistics.mean(float(x['log_support']) for x in xx);l=statistics.mean(float(x['log_length']) for x in xx);d=statistics.mean(float(x['log_density']) for x in xx)
  pooled[name]=dict(total_pairs=len(allx),positive_pairs=len(xx),zero_pairs=len(allx)-len(xx),log_support=s,log_length=l,log_density=d,length_share=l/s,density_share=d/s,scope='exploratory: Stage1 power failed; selected best triangles; signed shares may exceed 100% when the other component compensates')
 result=dict(verdict='FRONTIER_ADMITS' if held['status']=='PASS' else 'FAILED_CONTROL',published=published,heldout_hits=held['hits'],heldout_arms=8,decomposition=pooled,length_parameter_table=table,overlap_length_scope='Actual Eye overlap lengths are not in the authorized scalar allowlist; they were not read or inferred from arrays. Placement is conditional on L, with the universal floor requirement L>=25. Table lengths are synthetic design examples, not claimed Eye measurements.',design='Require a guaranteed aligned window L>=32 with >=25 distinct visited faces, equivalently window rho31<=7/31 for L=32; rho8<=7/31 is necessary but not sufficient. Preserve a read orbit >=25 and control repeats at ALL lags up to L-1, while arranging post-fork relative fixed faces outside the early window. No history-dependent reader is required by the witness.',period9_control=dict(length=32,rho8=rho8,support=len(set(seq)),conclusion='Even rho8=0 does not ensure 25 distinct faces; long-lag revisits must be controlled.'),ablation=abl,ablation_hits={name:sum(x['hit'] for x in abl if x['model']==name) for name in ['B_only','drop_E_without_refit']},cautions=['The frozen frontier is a modest density predictor conditional on an existing triangle and L. It is not a universal inequality or an existence predictor.','The successful ±15% grade is too permissive to establish a necessary lateness effect: inspect the post-test ablations.','No source/key prior or eight-arm empirical test can justify universal fixed-action-length exclusion; explicit fixed8 counterexamples refute that conclusion.','S2 and the other five structure floors are not outputs of this density law. The three-body counterexample is not a nine-body Eye model.','Source-side heavy repetition with plain K0 escapes any mandatory tradeoff by traversing a long read orbit; its natural-source probability is unmeasured.'])
 save('PLACEMENT.json',result)
 save('VERDICT.json',dict(verdict=result['verdict'],decomposition='EXPLORATORY: power6/8<7/8',toy_controls=read(OUT/'STAGE2.json')['status'],heldout=f"{held['hits']}/8",scope='finite-family density frontier admits the corner; not all-six-floor cipher validation',readable_unknown_text=False,gate_credit=0))
 print(json.dumps(result,indent=2))
 clock('Stage4 checkpoint')
if __name__=='__main__':main()
