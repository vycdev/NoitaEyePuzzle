print('CONTROLS761',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common761 import *
clock('faulty_consumers_before');faults=[]
def caught(name,correct,wrong):
 assert correct!=wrong,name+' escaped';faults.append(dict(name=name,status='CAUGHT',correct=correct,wrong=wrong))
eye=basic(sites=SITES);ev=events(sites=SITES)
caught('alias_counted_per_body_pair',eye['bins'],[sum(len(e['aliases'])for e in ev if e['bin']==k)for k in range(5)])
wrong=copy.deepcopy(TREE)
for e in wrong:e['lag']=e['c']-2;e['bin']=next((k for k,(lo,hi)in enumerate(BINS)if lo<=e['lag']<=hi),-1)
caught('lag_wrong_fork',eye['bins'],[sum(e['bin']==k for e in events(sites=SITES,tree=wrong))for k in range(5)])
wrong=copy.deepcopy(TREE)
for e in wrong:
 if e['i']==0 and e['j']==1:e['cross']=True
caught('same_pair_counted_cross',sum(eye['cross']),sum(e['cross']for e in events(sites=SITES,tree=wrong)))
# A finite late-clock fixture proves that eligibility stops at the shorter body.
caught('opportunities_past_end',sum(1 for e in TREE if e['c']>=98),sum(1 for c in range(98,137)for i,j in itertools.combinations(range(9),2)if 1<=c-fork(i,j)<=128))
seq=[[0]*OPEN[i]+list(range(1,L[i]-OPEN[i]+1))for i in range(9)];masked=masked_collision(seq);whole=collections.Counter(sum(seq,[]));wrongE=sum(v*v for v in whole.values())/sum(whole.values())**2
caught('E_unmasked',masked,wrongE)
# Real fit/density functions reject train rows, and LR direction has an asymmetric fixture.
rows=[]
for i in range(40):
 for a in('K0','R_6_3'):
  h='fixture'+str(i);r=dict(trial=761008000+i,arm=a,V=[(i%3)+(3 if a=='K0'else 0),1,2,3,4],Z=4,source_hash=h,fold=i%2);rows.append(r)
m=fit_lda(rows,'K0','R_6_3');d=densities(m,rows)
bad=copy.deepcopy(rows)
for r in bad:r['fold']=1
try:densities(m,bad);raise RuntimeError('training leak escaped')
except AssertionError:faults.append(dict(name='training_rows_in_densities',status='CAUGHT'))
correct=lr_from_counts([10,1,2,3,4,5,6,7,8,9],[1,10,2,3,4,5,6,7,8,9]);caught('inverted_LR',float(correct[0]),float(-correct[0]));assert correct[0]>0
assert load(P/'BRANCH_LEGALITY_FIXTURE.json')['wrong_clock_caught'];faults.append(dict(name='wrong_branch_switch_clock',status='CAUGHT',receipt='BRANCH_LEGALITY_FIXTURE.json'))
# Strict source control and an actual broken plaintext source.
b=SOURCE.strict_source(761009004);strict_check(b['pt']);bad=copy.deepcopy(b['pt']);i,j,t=SITES[0];bad[j][t]=bad[i][t]
try:strict_check(bad);raise RuntimeError('strict R0 flaw escaped')
except AssertionError:faults.append(dict(name='strict_R0_inequality_violation',status='CAUGHT'))
# Complete row adapter rejects duplicate joins and inconsistent scientific values.
r=dict(trial=761008000,arm='K0',language='en',source_hash='fixture',fold=int(objsha(['split761','fixture']),16)%2,V=[1,2,3,4,5],X=10,Z=5,tie_X=4,unequal_X=6)
for name,bad in [('duplicate_source_join',[r,r]),('inconsistent_counter',[dict(r,X=11)])]:
 try:validate_rows(bad);raise RuntimeError(name+' escaped')
 except AssertionError:faults.append(dict(name=name,status='CAUGHT'))
# Window detector consumer checks a full copied passage and a genuine missed one.
pt=[list(range(n))for n in L];pt[3][40:70]=pt[0][30:60];hh=dict(i=0,j=3,start=30,other_start=40,length=30,cross=True);assert detected(hh,[hh])and not detected(hh,[]);faults.append(dict(name='window_detection_adapter',status='PASS'))
assert describe([0]*128)['median95']==[0,0]
save('FAULTY_CONSUMERS.json',dict(status='PASS',rows=faults,lda_density_fixture=dict(expected_abs_bits=d['expected_abs_bits'],disjoint_training_and_held=True),strict_source_fixture_hash=objsha(b),source_fixture_generated_before_cohort=True))
save('CONTROL_READY_SEAL.json',dict(status='PASS',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),checklist_sha256=sha(P/'CONTROL_CHECKLIST.json'),controls_sha256=sha(P/'FAULTY_CONSUMERS.json'),rehearsal_sha256=sha(P/'FINALIZER_REHEARSAL.json'),protocol_sha256=sha(P/'PROTOCOL.json')))
clock('faulty_consumers_checkpoint')
