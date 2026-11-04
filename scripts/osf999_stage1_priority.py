"""Finish the frozen Eye proof and the directly matched null comparison."""
from osf999_common import *
from osf999_laws import free_r,capacity,menu
from osf999_nulls import null904
from osf999_nullcert import certificate
def combine(old,z):
 lb=max(old.get('lower_bound',0),z.get('lower_bound',0),z.get('dual_lower_bound',0));ub=min(old['upper_bound'],z.get('upper_bound',old['upper_bound']));assert lb<=ub
 return dict(label='EXACT_MINIMUM'if lb==ub else'BOUNDED_MINIMUM',minimum=ub if lb==ub else None,lower_bound=lb,upper_bound=ub,partition=z['partition']if z.get('upper_bound',999)<=old['upper_bound']else old['partition'],primary=old,exact_census=z,solution_count_lower_bound=1,solution_count_upper_bound='Bell(83), unlabelled partitions; no uniqueness claim')
def main():
 assert not(G/'outputs/eye_partition_proof_27.json').exists()and not(R/'FINNISH_PROOF_CAP999.json').exists(),'CONSUMED_EYE_PROOF_ALLOWANCE_NO_RETRY'
 fr=read(R/'FREE_R999.json');ct=read(G/'EYE_INPUT.json')['ciphertext'];eye={}
 write(R/'STAGE1_PRIORITY999.json',dict(reason='The first synthetic-null census exceeded its nominal30s total cap due LP/model construction overhead:34.56s A27/85.57s A30. Remaining15 synthetic-null censuses not started; owned stage1_finish helper interrupted during null1/A27. Preserve partial artifacts. Prioritize the frozen240s Eye proof per alphabet, then16 directly matched Eye-parent nulls with the unchanged20s CP partition solver.',matched_null_policy='Same pinned997 block builder and independent certificate,16 parents of the cached Eye packet, seeds999900000+4*j+i with j=4..7,i=0..3. No retries, map/score fitting or new state maps. This cohort policy was made explicit after the parent law result, before generating any matched null. Synthetic controls remain separate.',before_eye_parent_null_generation=True,copy_extension_qualification='See PUSH_ORDER_QUALIFICATION999.json; capacity/free model/menu were pushed before raw read.'))
 for A in[27,30]:
  clock('frozen_eye_proof_before',A=A);out=G/'outputs'/f'eye_partition_proof_{A}.json';t=time.monotonic();cp=subprocess.run([sys.executable,str(ROOT/'scripts/osf999_proof_worker.py'),str(G/'EYE_INPUT.json'),str(A),'eye','240',str(out)])
  assert cp.returncode==0;z=read(out);eye[str(A)]=combine(fr['eye'][str(A)],z);clock('frozen_eye_proof_checkpoint',A=A,label=eye[str(A)]['label'],lower=eye[str(A)]['lower_bound'],upper=eye[str(A)]['upper_bound'],wall_seconds=time.monotonic()-t);write(R/'FREE_EYE_PROOF_PROGRESS999.json',eye)
 matched=[]
 for i in range(16):
  assert elapsed()<3300,'STAGE1_55_MINUTE_LIMIT';seed=999900016+i;null,prod=null904(ct,seed);assert null is not None,prod;cert=certificate(ct,null,prod['permutation']);assert cert['label']=='NULL_CERTIFIED';path=G/'inputs'/f'eye_law_null_{i}.json';write(path,dict(ciphertext=null));item=dict(index=i,seed=seed,input_path=str(path.relative_to(ROOT)),label=cert['label'],certificate=cert,free={},capacity_holds={str(A):[m['id']for m in menu()if capacity(null,m,A)['label']=='CAPACITY_HOLDS']for A in[27,30]})
  for A in[27,30]:item['free'][str(A)]=free_r(null,A,20,seed=999032000+i)
  matched.append(item);write(R/'EYE_PARENT_NULLS999.json',dict(rows=matched,complete=len(matched)==16,policy_sha256=sha(R/'STAGE1_PRIORITY999.json')));clock('eye_parent_null_checkpoint',index=i,free={a:{k:v for k,v in z.items()if k in['label','minimum','lower_bound','upper_bound']}for a,z in item['free'].items()})
 synth=fr['nulls'];signal={str(A):eye[str(A)]['upper_bound']<min(z['free'][str(A)]['lower_bound']for z in matched)for A in[27,30]}
 write(R/'FREE_R999.json',dict(nulls=synth,eye_parent_nulls=matched,eye=eye,eye_strictly_below_every_null_certified=signal,comparison_nulls='16 certified Eye-parent nulls; original16 synthetic arithmetic-parent nulls separately retained.',definition='Reset k1 free map with previous-label0 padding; unlabelled partition of83 previous labels. Exact iff certified bounds meet.',partial_synthetic_census='FREE_R_PROGRESS999.json, not used as an exact minimum or significance claim.'))
 print(canon(dict(eye={a:{k:v for k,v in z.items()if k in['label','minimum','lower_bound','upper_bound']}for a,z in eye.items()},signal=signal)))
if __name__=='__main__':stage('stage1_prioritized_proof_and_matched_nulls',main)
