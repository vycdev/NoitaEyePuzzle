from common781 import *
import subprocess
def trial_for(slot,lawindex,ordinal):
 t=781000000+slot*60000000+lawindex*4000000+ordinal*1024
 while (t%9<3)!=(slot==0):t+=1
 return t
def run(slot):
 clock('stage3_before',slot=slot);catalog=read(D/'CATALOG.json')['laws'];laws=['BASELINE']+[x['id'] for x in catalog];checks={law:dict(law=law,language='en' if slot==0 else 'fi',accepted=0,attempts=0,source_drops=0) for law in laws};sourcecount=0
 # Meaningful full-size post-definition-repair verification also ensures the
 # numerical parent has started work before awaiting its serial Node constructor.
 n=0
 for q in rows(LANE3/'results/flat_arm_redteam_20261030/generated/main/packets.jsonl'):
  if q['id']!='K0':continue
  for s in [0,3]:assert canon(census(q['pt'],s))==canon(slow_census(q['pt'],s))
  n+=1
  if n==8:break
 assert not (G/f'sources{slot}.jsonl').exists(),'Fresh source output already exists; preserve rather than pool/rewrite.'
 # Each worker's serial Node child is awaited; at most two numerical consumers run.
 with (G/f'census{slot}.jsonl').open('w') as out,(G/f'sources{slot}.jsonl').open('w') as sf:
  for start in range(0,1024,64):
    jobs=[dict(law=law,ordinal=i,slot=slot,trial=trial_for(slot,li,i)) for i in range(start,start+64) for li,law in enumerate(laws)];j=G/f'jobs{slot}.json';j.write_text(canon(jobs));dest=G/f'source_chunk{slot}.jsonl';tag=f'census{slot}_node';log=(G/f'census{slot}_node.log').open('ab',buffering=0)
    rc=subprocess.run([str(G/'watch781'),tag,'600',str(D/'nodebridge781.py'),tag,str(D/'source781.cjs'),str(j),str(dest)],stdin=subprocess.PIPE,stdout=log,stderr=subprocess.STDOUT).returncode;log.close();assert rc==0,('source_node',law,start,rc)
    for q in rows(dest):
     law=q['law'];assert q['language']==('en' if slot==0 else 'fi');tp=ties(q['pt']);assert tp['no24'];c=checks[law];c['attempts']+=q['attempts'];c['source_drops']+=q['attempts']-1;c['accepted']+=1;sourcecount+=1
     z=dict(law=law,language=q['language'],ordinal=q['ordinal'],trial=q['trial'],book=q['book'],source_hash=digest(q['pt']),object_hash=digest(q),attempts=q['attempts'],dropped=q['dropped'],ties=tp,s0=census(q['pt'],0),s3=census(q['pt'],3))
     out.write(canon(z)+'\n')
     # Only newly generated sources are retained in this clone; no lane bulk is copied.
     sf.write(canon(q)+'\n')
    assert all(c['accepted']==start+64 for c in checks.values())
    for c in checks.values():c['source_failure_rate']=c['source_drops']/c['attempts']
    print('781_CENSUS',slot,'all_laws',start+64,'drops',sum(c['source_drops'] for c in checks.values()),flush=True)
    out.flush();sf.flush();save(f'CENSUS_PROGRESS_PART{slot}.json',dict(cells=list(checks.values()),clock=clock('stage3_chunk',slot=slot,accepted_per_law=start+64)))
 save(f'CENSUS_COUNTS_PART{slot}.json',dict(cells=list(checks.values()),accepted=sourcecount));checkpoint('stage3',slot,status='DONE',accepted=sourcecount)
