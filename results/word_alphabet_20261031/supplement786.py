print('786_SUPPLEMENT_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from base786 import *
import reduce786 as V

def run():
 clock('descriptive_supplement_before');sites={tuple(s) for s in read(ROOT/'results/eye_return_ties_20261030/SITES.json')['all_sites']};counts=collections.defaultdict(lambda:[0,0,0,0]);tied=collections.defaultdict(lambda:collections.defaultdict(lambda:[0,0]));lag=collections.defaultdict(lambda:collections.defaultdict(lambda:[0,0]));first=collections.defaultdict(collections.Counter)
 for q in rows(G/'main/packets.jsonl'):
  if q['id'] not in BUILT+REFS+[a+'_NULL' for a in BUILT]:continue
  ct=q['S'];pt=q.get('pt');keys=[q['id']+'/all',q['id']+'/'+q['language']]
  f=24;expected32={t for i,j,t in sites if (i,j)==(0,1) and 1<=t-f<=32};got32={t for t in range(f+1,f+33) if ct[0][t]==ct[1][t]};f2=20;expected64={t for i,j,t in sites if (i,j)==(6,8) and 1<=t-f2<=64};got64={t for t in range(f2+1,f2+65) if ct[6][t]==ct[8][t]};r1=min((t-24 for t in range(25,min(L[0],L[1])) if ct[0][t]==ct[1][t]),default=None);r2=min((t-20 for t in range(21,min(L[6],L[8])) if ct[6][t]==ct[8][t]),default=None)
  for key in keys:counts[key][0]+=1;counts[key][1]+=got32==expected32;counts[key][2]+=got64==expected64;counts[key][3]+=r1==r2==4
  if pt is None or q['index']>=256:continue
  for i,j in itertools.combinations(range(9),2):
   f=next(t for t,(a,b) in enumerate(zip(pt[i],pt[j])) if a!=b);differ=1;returned=False
   for g in range(1,65):
    t=f+g
    if t>=min(L[i],L[j]):break
    differ+=pt[i][t]!=pt[j][t];equal=ct[i][t]==ct[j][t]
    for key in keys:
     tied[key][str(differ)][0]+=1;tied[key][str(differ)][1]+=equal;lag[key][str(g)][0]+=1;lag[key][str(g)][1]+=equal
    if equal and not returned:
     for key in keys:first[key][canon([g,differ])]+=1
     returned=True
 save('FORK_ZERO_WEIGHT.json',dict(weight=0,columns=['n','exact_E1W1_lags1_32_mask','exact_E4E5_lags1_64_binary_string','both_first_return_lag4'],counts=dict(counts),scope='Only equality strings reconstructible from permitted SITES, never literal Eye labels or a selector.'))
 save('TIED_RETURN_UNITS.json',dict(weight=0,blocks_per_cell=256,definition='Number of differing aligned plaintext units from the fork inclusive through the tested return. Lag remains output labels. Same formula applied to word units and letter references.',by_differing_units={k:{d:dict(opportunities=o,returns=r,rate=r/o,qualification='Descriptive pair-position rate; observations within a block are dependent, so no iid confidence interval is claimed.') for d,(o,r) in v.items()} for k,v in tied.items()},by_lag={k:{d:dict(opportunities=o,returns=r,rate=r/o) for d,(o,r) in v.items()} for k,v in lag.items()},first_return_lag_and_difference={k:dict(v) for k,v in first.items()}))
 projections=read(D/'PROJECTIONS_PRE_DRAW.json');z=V.load_tables('MAIN_TABLES');compare={}
 for a in BUILT:
  g=z['groups'][a+'/all'];p=projections['cells'][a];compare[a]={}
  for key in ['S2','M','largest']:
   val=g['scalar'][key]['median'];compare[a][key]=dict(projected=p[key],observed=val,in_range=p[key][0]<=val<=p[key][1])
  rate=g['events']['CMm5']['share'];compare[a]['CMm5_rate']=dict(projected=p['CMm5_rate'],observed=rate,in_range=p['CMm5_rate'][0]<=rate<=p['CMm5_rate'][1]);compare[a]['bins']=[dict(projected=b,observed=g['bins']['bins'][i]['median'],in_range=b[0]<=g['bins']['bins'][i]['median']<=b[1]) for i,b in enumerate(p['bins'])]
 save('PROJECTION_COMPARISON.json',dict(cells=compare,frozen_before_draws=True,selection_weight=0));checkpoint('descriptive_supplement',status='DONE')
if __name__=='__main__':run()
