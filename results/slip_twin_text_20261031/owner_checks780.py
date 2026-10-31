print('780_OWNER_CHECKS_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from runtime780 import *
clock('late_owner_checks_before');rs=list(rows(SAVED/'rows.jsonl'));by=collections.defaultdict(list)
for r in rs:by[r['id']].append(r)
checks=[]
def check(name,claimed,actual):checks.append(dict(name=name,claimed=claimed,actual=actual,confirmed=claimed==actual))
for b,claimed in [('R_6_3_W2',[1184,147])]:
 aa={r['trial']:r for r in by['TWIN_ARC20']};bb={r['trial']:r for r in by[b]};ts=sorted(aa.keys()&bb.keys());p=ptest([aa[t]['LATE4']for t in ts],[bb[t]['LATE4']for t in ts]);check('LATE4 TWIN-only:'+b+'-only',claimed,[p['n10'],p['n01']])
for f,claim in [('CMm',[63,47]),('LCM',[35,5]),('MF',[1273,184])]:
 aa={r['trial']:r for r in by['TWIN_ARC20']};bb={r['trial']:r for r in by['R_6_3_W2']};ts=sorted(aa.keys()&bb.keys());p=ptest([aa[t][f]for t in ts],[bb[t][f]for t in ts]);check(f+' paired TWIN:R63',claim,[p['n10'],p['n01']])
for a,k in [('TWIN_ARC20',5),('R_6_3_W2',12),('K0_W1',9),('K0_F1',17)]:check(a+' CMm5',k,sum(r['CMm5']for r in by[a]))
for a,k in [('TWIN_ARC20',65),('R_6_3_W2',169)]:
 no_band=sum(r['bins'][0]<=6 and r['bins'][1]>=8 and r['bins'][2]<=24 and r['bins'][3]>=28 and r['bins'][4]<=24 for r in by[a]);with_band=sum(45<=r['S2']<=95 and r['bins'][0]<=6 and r['bins'][1]>=8 and r['bins'][2]<=24 and r['bins'][3]>=28 and r['bins'][4]<=24 for r in by[a]);check(a+' five-bin box withoutS2',k,no_band);checks.append(dict(name=a+' frozenLATE5 withS2',actual=with_band))
check('TWIN S2 median',90,statistics.median(r['S2']for r in by['TWIN_ARC20']));check('TWIN raw medians',[4,13,26,42,33],[statistics.median(r['bins'][i]for r in by['TWIN_ARC20'])for i in range(5)]);check('TWIN largest median',67,statistics.median(r['largest']for r in by['TWIN_ARC20']));check('TWIN five corners allOmega<=.011',True,all(r['Omega']<=.011 for r in by['TWIN_ARC20']if r['CMm5']))
v=[r for r in by['TWIN_ARC20']if r['LATE4']];check('TWIN LATE4 first failure passages',654,sum(r['first_failed']=='passages'for r in v))
bal=read(D/'SAVED_BALANCED_RECOUNT.json');kernels=bal['kernels'];rates={a:{k:v for k,v in kernels[a].items()if k in ['4/13+/1','4/5-12/1','3/1-4/1','3/5-12/1','3/13+/1']}for a in kernels};check('TWIN d>12 bin17-32 ties',45986,kernels['TWIN_ARC20']['4/13+/1']['n'])
p=plan780('SB3L',3);check('SB3L imposed bin3/4',[48,136],F.bins_from_ids(p['ids'])[2:4]);check('Eye raw gap2-64',564,read(D/'EYE_GAP_DEFINITION.json')['raw']['total']);check('Eye dedup gap2-64',552,read(D/'EYE_GAP_DEFINITION.json')['dedup']['total'])
save('OWNER_COUNTS_RECOUNT.json',dict(role='LATE_DESCRIPTIVE',zero_weight=True,checks=checks,kernel_rates=rates,lead_required_rate=.090,qualification='The .090 requirement belongs to the earlier frozen arithmetic and source prior, not a new estimated success threshold; current source/kernel projections were frozen before draw.',no_new_ciphers=True));print(canon(dict(checks=checks,kernel_rates=rates)),flush=True);checkpoint('late_owner_checks',passed=True,zero_weight=True)
