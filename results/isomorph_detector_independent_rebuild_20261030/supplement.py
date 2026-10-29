import json,sys
sys.dont_write_bytecode=True
import rebuild as r
r.clock('supplement_start')
cases=[]
for repeats in (2,3):
 a=list(range(24));a[-repeats:]=a[:repeats];b=[x+100 for x in a];cases.append(('repetition_'+str(repeats),[a,b]+[[] for _ in range(7)]))
for equal in (6,7):
 a=list(range(24));a[-3:]=a[:3];b=[x+100 for x in a]
 for i in range(3,3+equal):b[i]=a[i]
 cases.append(('equality_'+str(equal),[a,b]+[[] for _ in range(7)]))
a=[i%13 for i in range(60)];b=[x+40 for x in a];b[32]=100;cases.append(('overlapping_late_conflict',[a,b]+[[] for _ in range(7)]))
results={}
for name,S in cases:
 v=r.detect(S);assert v==r.oracle(S);results[name]=len(v)
 v2=r.detect(S[::-1]);assert v2==r.oracle(S[::-1])
assert results['repetition_2']==0 and results['repetition_3']==1 and results['equality_6']==1 and results['equality_7']==0 and results['overlapping_late_conflict']>=2
(r.R/'SUPPLEMENT.json').write_text(json.dumps({'algorithmic_carriers_not_physical':True,'results':results,'reverse_oracle_matches':True,'post_seal_supplement':True},indent=2)+'\n')
r.clock('supplement_checkpoint')
