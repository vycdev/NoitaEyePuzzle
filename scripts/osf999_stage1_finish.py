from osf999_common import *
from osf999_free_exact import exact
def merge(old,z):
 if 'upper_bound'not in old:return old
 lb=max(old['lower_bound'],z.get('lower_bound',z.get('dual_lower_bound',0)));ub=min(old['upper_bound'],z.get('upper_bound',old['upper_bound']));mp=z['partition']if z.get('upper_bound',999)<=old['upper_bound']else old['partition'];assert lb<=ub
 return dict(label='EXACT_MINIMUM'if lb==ub else'BOUNDED_MINIMUM',minimum=ub if lb==ub else None,lower_bound=lb,upper_bound=ub,partition=mp,primary=old,exact_census=z,solution_count_lower_bound=1,solution_count_upper_bound='Bell(83); no uniqueness claim')
def main():
 fr=read(R/'FREE_R999.json');rows=[]
 for item in fr['nulls']:
  i=item['index'];ct=read(G/'inputs'/f'law_null_{i}.json')['ciphertext'];rr={}
  for A in[27,30]:
   assert elapsed()<3300,'STAGE1_55_MINUTE_LIMIT';z=exact(ct,A,'null'+str(i),30);rr[str(A)]=merge(item['free'][str(A)],z);clock('free_exact_null',index=i,A=A,label=rr[str(A)]['label'],lower=rr[str(A)]['lower_bound'],upper=rr[str(A)]['upper_bound'])
  item['free']=rr;rows.append(item);write(R/'FREE_R_PROGRESS999.json',dict(nulls=rows))
 ct=read(G/'EYE_INPUT.json')['ciphertext'];eye={}
 for A in[27,30]:
  assert elapsed()<3300,'STAGE1_55_MINUTE_LIMIT';z=exact(ct,A,'eye',240);eye[str(A)]=merge(fr['eye'][str(A)],z);clock('free_exact_eye',A=A,label=eye[str(A)]['label'],lower=eye[str(A)]['lower_bound'],upper=eye[str(A)]['upper_bound'])
 signal={str(A):eye[str(A)]['upper_bound']<min(z['free'][str(A)]['lower_bound']for z in rows)for A in[27,30]}
 write(R/'FREE_R999.json',dict(nulls=rows,eye=eye,eye_strictly_below_every_null_certified=signal,definition='Reset k1 free map, common previous-label0 padding; all83 previous labels partitioned. Exact iff matching certified lower/upper bounds.',scope='Feasible upper bounds alone cannot establish a ciphertext-only structural signal.'))
 print(canon(dict(eye={a:{k:v for k,v in z.items()if k in['label','minimum','lower_bound','upper_bound']}for a,z in eye.items()},signal=signal)))
if __name__=='__main__':stage('stage1_exact_partition_certification',main)
