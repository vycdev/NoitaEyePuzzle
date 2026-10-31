print('TABLES761',flush=True)
import faulthandler;faulthandler.enable()
from common761 import *
def cohort_summary(rows):
 validate_rows(rows);out={}
 for arm in dict.fromkeys(r['arm']for r in rows):
  for lang in('all','en','fi'):
   v=[r for r in rows if r['arm']==arm and(lang=='all'or r['language']==lang)]
   if not v:continue
   z=dict(n=len(v),scalars={f:describe([r.get(f)for r in v])for f in('X','Z','raw_X','raw_Z','tie_X','unequal_X','S2','E8','E','E_Z','collision','delimiter_X','other_tie_X')},vectors={f:[describe([r[f][k]for r in v])for k in range(5)]for f in('V','raw_V','tie_V')})
   if 'floors'in v[0]:z['floors']={f:dict(values=describe([r['floors'][f]for r in v]),count=sum(r['floor_hits'][f]for r in v),exact95=cp(sum(r['floor_hits'][f]for r in v),len(v)))for f in V.C.FLOORS}
   if 'H_same'in v[0]:z['detected_windows']={f:describe([r[f]for r in v])for f in('H_same','H_cross')}
   out[arm+'/'+lang]=z
 return out

def transfer_arithmetic(rows):
 # Counts of independently excluded opening-node opportunities, not raw aliases.
 forbidden=[e for e in TREE if e['cross']and any((i,j,e['c'])in set(map(tuple,SITES))for i,j in e['aliases'])]
 bylag=collections.Counter(e['lag']for e in forbidden);out={}
 for arm in dict.fromkeys(r['arm']for r in rows):
  v=[r for r in rows if r['arm']==arm];rates=[]
  for lag in range(1,65):
   sums={f:sum(r['transfer_lag'][lag-1][f]for r in v)for f in('tie_hits','ties','unequal_hits','unequal')};tr=sums['tie_hits']/sums['ties']if sums['ties']else None;ur=sums['unequal_hits']/sums['unequal']if sums['unequal']else None;rates.append(dict(lag=lag,**sums,tie_rate=tr,unequal_rate=ur,net_gain=tr-ur if tr is not None and ur is not None else None))
  valid=[e for e in TREE if e['cross']and e['lag']<=32 and rates[e['lag']-1]['net_gain']is not None];gain=sum(rates[e['lag']-1]['net_gain']for e in valid)/len(valid);gain_time=statistics.mean(r['net_gain']for r in rates[:32]if r['net_gain']is not None);gap=18-statistics.median(r['X']for r in v)
  effect=sum(bylag[r['lag']]*r['net_gain']for r in rates if r['net_gain']is not None);effect32=sum(bylag[r['lag']]*r['net_gain']for r in rates[:32]if r['net_gain']is not None)
  out[arm]=dict(transfer_by_lag=rates,excluded_cross_node_positions=len(forbidden),all_cross_positions=sum(e['cross']for e in TREE),excluded_lag1_32=sum(e['lag']<=32 for e in forbidden),expected_suppression_by_excluded_ties_all=effect,expected_suppression_X=effect32,net_gain_uniform_opportunity=gain,net_gain_uniform_lag=gain_time,extra_ties_to_lift_median_to18=max(0,gap)/gain if gain>0 else None,extra_ties_uniform_lag=max(0,gap)/gain_time if gain_time>0 else None,median_X_gap=gap,scope='Report-only linear replacement of unequal opportunities by natural letter ties using each arm own conditional transfer,uniform eligible node positions or uniform lags. Not a source law and not a prediction for a newly drawn block; marginal correlation/key/source conditioning limits transport.')
 return dict(status='REPORT_ONLY',forbidden_by_lag=dict(bylag),arms=out)

def stage3_tables(rows,frame):
 allr=rows+frame;summary=cohort_summary(allr);k=[r for r in rows if r['arm']=='K0'];b=[r for r in rows if r['arm']=='K0_BRANCH'];f=[r for r in frame if r['arm']=='FRAME_PRODUCT_c32'];p=float(mannwhitneyu([r['X']for r in f],[r['X']for r in k],alternative='greater').pvalue)
 branch_med=statistics.median(r['X']for r in b);branch_E=statistics.median(r['E']for r in b);instrument=dict(FRAME_above_K0_p=p,FRAME_pass=p<.01,K0_BRANCH_median=branch_med,K0_BRANCH_E_median=branch_E,branch_limit=1.5*branch_E,branch_pass=branch_med<=1.5*branch_E);instrument['pass']=instrument['FRAME_pass']and instrument['branch_pass']
 models={}
 for a,c in[('K0','R_6_3'),('K0','K0_LOW'),('IRREG_R6_3','K0')]:models[a+'_over_'+c]=densities(fit_lda(rows,a,c),rows)
 primary=models['K0_over_R_6_3'];power=dict(pass_=all(x>=1 for x in primary['expected_abs_bits'].values()),expected_abs_bits=primary['expected_abs_bits'],threshold_bits=1.0)
 return summary,instrument,models,power

def eye_placement(rows,models,eye):
 x=eye['X'];out={}
 for arm in ARMS:
  v=[r['X']for r in rows if r['arm']==arm];n=len(v);lt=sum(a<x for a in v);le=sum(a<=x for a in v);mid=(lt+.5*(le-lt))/n
  # Exact separate CDF bounds, conservative union interval for mid-distribution rank.
  out[arm]=dict(n=n,X=x,midrank=mid,strict_less=lt,equal=le-lt,rank_exact95_envelope=[cp(lt,n)[0],cp(le,n)[1]],q995=describe(v)['q995'])
 feats=np.array(eye['cross']+[eye['Z']],float);lr={}
 for tag,d in models.items():
  s=float(np.asarray(d['model']['w'])@feats+d['model']['bias']);b=int(np.searchsorted(d['bounds'],s,side='right'));lr[tag]=dict(score=s,bin=b,log2_LR=d['log2_LR'][b])
 return dict(arm_placements=out,likelihoods=lr,above_all=all(x>out[a]['q995']for a in('K0','K0_LOW','R_6_3','IRREG_R6_3')),log2_LR=lr['K0_over_R_6_3']['log2_LR'],indicator='INDICATOR_OUT'if x>out['K0_BRANCH']['q995']else'INDICATOR_SURVIVES')
