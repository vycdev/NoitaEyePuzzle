print('788_FRAME_CENSUS_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from adapter788 import *
from legality788 import cycles
def run():
 checkpoint('frame_census_before');path=G/'K0_frames.jsonl';stats=Counter();attempts=[];obstructions=Counter();n=0
 with path.open('w')as f:
  for slot in [0,1]:
   for line in(G/'main'/f'part{slot}'/'packets.jsonl').open():
    p=json.loads(line)
    if p['id']!='K0_F1L':continue
    k=p['key'];assert all(k['actions'][a][r]!=k['read'][a]for a in range(len(k['read']))for r in k['read']);cs=cycles(k['S'],k['read'][0]);order=sum(cs,[]);frame=[]
    for nf,nn in [(14,13),(21,20)]:
     WF=[x for x in order if x in k['regionF']][:nf];WN=[x for x in order if x in k['regionN']][:nn];W=set(WF+WN);forced=[x for x in k['read']if k['S'][x]in k['read']];blocked=[x for x in forced if x not in W]
     obstructions[str(nf)+'/'+str(nn),bool(blocked)]+=1;proto=dict(k,dial=dict(WF=WF,WN=WN,cycles=cs));frame.append(dict(sizes=[nf,nn],WF=WF,WN=WN,spans=orbit_spans(proto),unmovable_read_preimages=blocked,mandatory_read_preimages=forced,qualification='Frame metadata only; no replacement K0A key built or selected.'))
    cy=sorted(map(len,cs));stats[str(cy)]+=1;attempts.extend(k['core_attempts']);f.write(canonical(dict(trial=p['trial'],index=p['index'],language=p['language'],S_cycle_types=cy,frames=frame,plain_RA12_attempts_per_letter=k['core_attempts'],guard_firings=0,guard_zero_proof='All accepted U_a avoid read[a] on the read bank, independent of text.'))+'\n');n+=1
    if n%128==0:heartbeat()
 write(D/'K0_FRAME_CENSUS.json',dict(n=n,path=str(path.relative_to(ROOT)),sha256=filehash(path),bytes=path.stat().st_size,cycle_types=dict(stats),plain_RA12_attempts=T.desc(attempts),guard_firings=0,guard_firings_by_proof_and_separate_decode=True,obstruction_counts={str(k):v for k,v in obstructions.items()},scope='Unconditional unchanged K0 main frames. Obstruction is a necessary impossibility certificate for the requested restricted proposal; absence is not a success or legal-key selection. K0A remains NOT_BUILT after its first cap.'))
 checkpoint('frame_census_complete',keys=n)
if __name__=='__main__':run()
