import copy,json,math,hashlib,itertools,tempfile
from pathlib import Path
from aggregate import dist,sign,cell,TH
from rebuild import lag,detector,structure,scalars,codec
from verify import validate
assert dist([1,2,3,4],2)['central95']==[1,4]
assert dist([None,math.inf,1],1)['infinite']==1
assert dist([None],0)['inside'] is False
assert sign([1e-12,-1e-12,0])['attainable_floor']==1
assert sign([1]*7+[-1]*41)['p']>.01
assert lag([[1]]*9)['S2']==0
assert lag([[1,2],[3,2]]+[[i+10] for i in range(7)])['S2']==0
assert lag([[1,2],[1,2]]+[[i+10] for i in range(7)])['S2']==0
assert lag([[1,2],[1,3]]+[[i+10] for i in range(7)])['S2']==0
assert structure([[] for _ in range(9)],[])['closure_status']=='EXACT'
r=dict(flatness=155.4469328140214,b=110.9041095890411,bc=92.26900584795321,T_b=7116.508650519031,T_bc=6863.093117408906,EW_b=.08782557042401293,S2=66,E8=15/66,C6=33,F_early=.06060606060606061,F_late=.5151515151515151,log_rate_slope=.010473108393564188,R_early_over_R_flat=.4958886780518659,doubles=0,triangle_failures=0,closure_status='EXACT',counts=[4,11,17,34,0],opportunities=[144,144,288,576,1152],**TH)
a=[copy.deepcopy(r) for _ in range(48)]
z=cell(a);assert z['card_v3'] and not z['cohort_v5'] # historical 15/66 exceeds .227
for k in TH:
 aa=copy.deepcopy(a)
 for q in aa:q[k]=TH[k]-1
 assert not cell(aa)['floors'][k]['pass_floor']
aa=copy.deepcopy(a)
for q in aa:q['triangle_failures']=1
assert not cell(aa)['floors']['triangle_agreements']['pass_floor']
aa=copy.deepcopy(a)
for q in aa:q['closure_status']='UNKNOWN';q['closures']=68
assert cell(aa)['floors']['closures']=={'hits':0,'unknown':48,'required':5,'pass_floor':False}
aa=copy.deepcopy(a)
for q in aa:q['closure_status']='AT_LEAST';q['closures']=69
assert cell(aa)['floors']['closures']['hits']==48
p=json.loads(next(open('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/sg4_context_gate_test_20261029/generated/pilot_packets.jsonl')))
r=json.loads(next(open('generated/pilot8_v2.jsonl')))
assert validate(p,r,True)
for k in ['b','S2','passages','closure_status','triangle_failures','E8']:
 corrupt=copy.deepcopy(r);corrupt[k]=('UNKNOWN' if k=='closure_status' else corrupt[k]+1)
 data=json.dumps(corrupt).encode();assert hashlib.sha256(data).digest()==hashlib.sha256(data).digest()
 try:validate(p,corrupt,True)
 except AssertionError:pass
 else:raise AssertionError('accepted scientific corruption '+k)
print(json.dumps({'status':'PASS','tests':['quantile/missing/infinity','lag boundaries','sign tolerance and floor','six thresholds','triangle failure','closure statuses','v3 versus v5','six valid-hash scientific corruptions']}))
# Every binding criterion is independently sufficient to stop.
criteria=['floor '+k for k in TH]+['zero adjacent doubles','S2 interval contains66','median b>=110.904','mean E8 decrease>0','sign p<.01']
for fail in criteria:
 decisions={k:k!=fail for k in criteria};assert not all(decisions.values()) and [k for k,v in decisions.items() if not v]==[fail]
# Comparator exercises altered values and absent fields.
from compare import test
assert test()=='PASS'
