import copy,json,hashlib
from replay import HERE,clock,save
from execute_fixed import compare
clock('postseal_fault_rehearsal_start')
first=json.loads((HERE/'generated/corrected_first/result.json').read_text()); book='1400';cell='C83_two'; mutations={}
for name in ['orientation','K_boundary','weight','maximum_cell','rational','prose']:
 x=copy.deepcopy(first)
 if name=='orientation':x['tables'][book][cell]['natural'][0]+=1
 if name=='K_boundary':x['source'][book]['histogram'][1]+=1
 if name=='weight':x['aggregate'][cell]['natural']['curve'][0]='1/2'
 if name=='maximum_cell':x['maxima']['C83']['natural']['S2']['ties']=['wrong']
 if name=='rational':x['aggregate'][cell]['uniform']['S2']='1/3'
 if name=='prose':x['report']+='wrong numerical report\n'
 data=json.dumps(x,sort_keys=True).encode();decoded=json.loads(data);diff=compare(first,decoded);assert diff;mutations[name]={'rehash':hashlib.sha256(data).hexdigest(),'first_difference':diff}
save(HERE/'POSTSEAL_FAULT_REHEARSAL.json',{'status':'PASS','timing':'post-seal; not credited as a pre-census control','faults':mutations});clock('postseal_fault_rehearsal_checkpoint');print('postseal rehashed structured faults:',len(mutations))
