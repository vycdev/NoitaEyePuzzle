"""Independent literal recheck of every OPEN call and all sampled deaths."""
from m90_1108_checker import *
import multiprocessing as mp

def one(task):
 m,tag,packet,old=task;tick=time.perf_counter();z=literal_fixedpoint(m,packet,[(b,t,g)for b,row in enumerate(packet)for t,g in enumerate(row)])
 assert z['status']==old,(m['name'],tag,z,old)
 return dict(family=m['family'],key=m['key'],packet=tag,recorded=old,literal=z,seconds=time.perf_counter()-tick)

def main():
 clock('stage5_literal_before');s=read(R/'SWEEP1108.json');rows=read(G/'legality_rows.json')['rows'];members={(m['family'],m['key']):m for m in read(G/'frozen_members.json')};packets={'Eye':read(G/'Eye.json')['ciphertext']}
 for i in range(4):packets['null'+str(i)]=read(G/f'Eye_null{i}.json')['ciphertext']
 opened=[r for r in rows if r['verdict']['status']=='OPEN'];dead=[r for r in rows if r['verdict']['status']=='EMPTY'];sample=random.Random(1108500000).sample(dead,min(500,len(dead)))
 tasks=[(members[r['family'],r['key']],r['packet'],packets[r['packet']],r['verdict']['status'])for r in opened+sample]
 outcomes=[];progress=G/'literal_progress.jsonl'
 assert not progress.exists(),'NO_DUPLICATE_INDEPENDENT_REPLAY'
 # Twoownchildren total. The parent waits onthepoolanddoesnonumericalwork.
 with mp.get_context('spawn').Pool(2)as pool:
  for z in pool.imap_unordered(one,tasks,chunksize=1):
   outcomes.append(z)
   with progress.open('a')as out:out.write(json.dumps(z,sort_keys=True)+'\n')
   if len(outcomes)%10==0:clock('stage5_literal_progress',complete=len(outcomes),total=len(tasks))
 outcomes.sort(key=lambda r:(r['packet'],r['family'],r['key']));write(G/'independent_literal.json',dict(rows=outcomes))
 write(R/'INDEPENDENT_RECHECK1108.json',dict(status='PASS',OPEN_calls_rechecked=len(opened),Eye_OPEN_members_rechecked=sum(r['packet']=='Eye'for r in opened),deaths_total=len(dead),deaths_sampled=len(sample),all_deaths_if_fewer_than500=len(dead)<500,workers=2,library_threads=1,literal_body_paths_unmerged=True,implementation=pin(ROOT/'scripts/m90_1108_checker.py'),details=pin(G/'independent_literal.json'),disagreements=0,elapsed_sum_seconds=sum(r['seconds']for r in outcomes)))
 clock('stage5_literal_complete',calls=len(outcomes));checkpoint('stage5 independently recheck every Eye and null open member')
if __name__=='__main__':main()
