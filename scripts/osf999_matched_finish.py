"""Resume only the already frozen matched null work; never retry an Eye proof."""
from osf999_common import *
from osf999_laws import free_r,capacity,menu
from osf999_nulls import null904
from osf999_nullcert import certificate
def main():
 assert not(R/'EYE_PARENT_NULLS999.json').exists(),'NO_NULL_COHORT_RETRY'
 fr=read(R/'FREE_R999.json');eye=fr['eye'];eye['27']=read(R/'FREE_EYE_PROOF_PROGRESS999.json')['27'];eye['30']['incomplete_proof']=read(R/'FINNISH_PROOF_CAP999.json');ct=read(G/'EYE_INPUT.json')['ciphertext'];matched=[]
 write(R/'HELPER_CLEANUP999.json',dict(owned_exec_groups=[dict(session=21308,exit_code=130),dict(session=63497,exit_code=130)],proof_subprocess='Ctrl-C delivered to owned execution group; no holders of exact owned partition.dylib found by lsof after collection.',exact_process_lookup='Targeted pgrep unavailable: sysmon service not found; no process information obtained.',unrelated_process_intervention=False,new_research_workers=2))
 for i in range(16):
  assert elapsed()<3300,'STAGE1_55_MINUTE_LIMIT';seed=999900016+i;null,prod=null904(ct,seed);assert null is not None,prod;cert=certificate(ct,null,prod['permutation']);assert cert['label']=='NULL_CERTIFIED';path=G/'inputs'/f'eye_law_null_{i}.json';write(path,dict(ciphertext=null));item=dict(index=i,seed=seed,input_path=str(path.relative_to(ROOT)),label=cert['label'],certificate=cert,free={},capacity_holds={str(A):[m['id']for m in menu()if capacity(null,m,A)['label']=='CAPACITY_HOLDS']for A in[27,30]})
  for A in[27,30]:item['free'][str(A)]=free_r(null,A,20,seed=999032000+i)
  matched.append(item);write(R/'EYE_PARENT_NULLS999.json',dict(rows=matched,complete=len(matched)==16,policy_sha256=sha(R/'STAGE1_PRIORITY999.json')));clock('eye_parent_null_checkpoint',index=i,free={a:{k:v for k,v in z.items()if k in['label','minimum','lower_bound','upper_bound']}for a,z in item['free'].items()})
 signal={str(A):eye[str(A)]['upper_bound']<min(z['free'][str(A)]['lower_bound']for z in matched)for A in[27,30]}
 write(R/'FREE_R999.json',dict(nulls=fr['nulls'],eye_parent_nulls=matched,eye=eye,eye_strictly_below_every_null_certified=signal,comparison_nulls='16 certified Eye-parent nulls;16 synthetic arithmetic-parent nulls retained separately.',definition='Reset k1 free map with previous-label0 padding; unlabelled partition of83 previous labels. Exact iff certified bounds meet.',partial_synthetic_census='FREE_R_PROGRESS999.json. Uncompleted Finnish Eye proof has no added bound credit.'))
 print(canon(dict(eye={a:{k:v for k,v in z.items()if k in['label','minimum','lower_bound','upper_bound']}for a,z in eye.items()},signal=signal)))
if __name__=='__main__':stage('stage1_matched_nulls_resume',main)
