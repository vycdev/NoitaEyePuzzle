print('780_RESUME_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
import campaign780 as CAM
from runtime780 import *
ORIGINAL_KEYS=keys780
def batched_keys(jobs,folder):
 out=folder/'keys.jsonl';old={};incomplete_tail=0
 if out.exists():
  for line in out.open():
   try:q=json.loads(line)
   except json.JSONDecodeError:incomplete_tail+=1;continue
   old[q['trial']]=digest(q)
  assert len(old)<len(jobs)and incomplete_tail<=1
  archive=folder.parent/'keys_before_no_value1';assert not archive.exists();folder.rename(archive)
 folder.mkdir(parents=True,exist_ok=True);result={};batches=[]
 with out.open('x')as f:
  for at in range(0,len(jobs),512):
   path=folder/('batch_'+str(at));part=ORIGINAL_KEYS(jobs[at:at+512],path)
   for job in jobs[at:at+512]:
    q=part[job['trial']];result[q['trial']]=q;f.write(canon(q)+'\n')
    if q['trial']in old:assert digest(q)==old[q['trial']],q['trial']
   f.flush();batches.append(dict(start=at,n=len(part),objects_hash=digest([part[j['trial']]for j in jobs[at:at+512]]),pins_hash=sha(path/'pins.json')));clock('batched_keys_progress',completed=len(result),total=len(jobs))
 assert set(result)=={j['trial']for j in jobs};proof=dict(passed=True,batch_size=512,batches=batches,old_completed_prefix_objects=len(old),old_prefix_hash=digest(sorted(old.items())),new_prefix_hash=digest(sorted((t,digest(result[t]))for t in old)),incomplete_tail=incomplete_tail,every_completed_old_object_identical=True,main_ciphers_before_repair=0,law_proof='Unedited keys759 invokes TC.makeKey and Core.key for each job using its own declared trial; no cross-job RNG state or outcome selection is introduced. Unedited constructors, seeds, job order and complete object values retained.',execution_adapter_hash=sha(D/'resume780.py'),native_watchdog_unchanged=True)
 save('NO_VALUE_REPAIR1_EQUIVALENCE.json',proof);save('pins.json',dict(batches=batches),folder)
 return result
def main():
 clock('no_value1_before');assert not(G/'main/rows.jsonl').exists();st=state();r=read(D/'REPAIRS.json');assert r['no_value_repairs']==0;r['no_value_repairs']=1;r['events'].append(dict(kind='postcohort_no_value',number=1,description='The low-CPU Python key-exec wrapper waited for a busy Node constructor for90seconds; native watch recorded STARTUP_STALL and killed that own child group. Its automatic retry then correctly refused the existing partial output (EEXIST). No main cipher was produced. Preserve all partial objects; execute the same job list in512-job batches, with every completed old object compared by hash before any cipher.',proof='NO_VALUE_REPAIR1_EQUIVALENCE.json'));save('REPAIRS.json',r);st['no_value_repairs']=1;seal(st);CAM.keys780=batched_keys;CAM.main()
if __name__=='__main__':main()
