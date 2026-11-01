print('787_COHORT_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from adapter787 import *
from decision787 import *
def run(slot,stage,n):
 checkpoint(stage+f'_before_part{slot}',n=n)
 if stage!='rehearsal':assert state()['controls_done']and(D/'PRECOHORT_SEAL.json').exists()
 folder=G/stage/f'part{slot}';folder.mkdir(parents=True,exist_ok=True);assert not(folder/'rows.jsonl').exists(),'preserve prior rows'
 arms=PRIMARY+(['K0_W1','R63_W2']if stage=='pilot'else[])+(['Q4_D0']if stage=='rehearsal'else[])
 nulln=8 if stage=='rehearsal'else 64 if stage=='pilot'else read(D/'MAIN_ALLOCATION.json')['nulln']
 base={'rehearsal':787010000,'pilot':787100000,'main':787200000}[stage]
 start=time.monotonic();accepted=attempted=0;counts=Counter();drops=[];kc={};secs=Counter();orbit=Counter();spans=[]
 with(folder/'rows.jsonl').open('x')as rf,(folder/'packets.jsonl').open('x')as pf,(folder/'sources.jsonl').open('x')as sf:
  while accepted<n//2:
   assert elapsed()<11700,'validation and delivery reserve'
   i=2*attempted+slot;t=base+i
   if t not in kc:
    jobs=[dict(trial=base+2*j+slot,index=2*j+slot,A=len(T.S.book_for(2*j+slot)['alphabet']))for j in range(attempted,attempted+(4 if stage=='rehearsal'else 128))]
    tic=time.monotonic();kc.update(keys(jobs,folder/f'keys{attempted}'));secs['keys']+=time.monotonic()-tic
   tic=time.monotonic();sources={}
   for a in arms:
    kk=kind(a)
    if kk not in sources:sources[kk]=source(t,i,a)
   secs['sources']+=time.monotonic()-tic
   bad={k:T.no24(s['pt'])for k,s in sources.items()if T.no24(s['pt'])is not None};attempted+=1
   if bad:drops.append(dict(trial=t,index=i,type='SOURCE_NO24',bad=bad,all_cells=True,encoder_calls=0));continue
   rr=[];pp=[];basekeys=kc[t]['keys']
   for a in arms:
    if stage=='main'and a=='R63_SB3L'and accepted>=read(D/'MAIN_ALLOCATION.json')['r63n']//2:continue
    k=makekey(a,basekeys,t);auditkey(a,k);s=sources[kind(a)];tic=time.monotonic();p=packet(s,k,a,stage);r=measure(p);secs['originals']+=time.monotonic()-tic
    assert not r['doubles'],('NO_DOUBLE',a,t);pp.append(p);rr.append(r)
    if a in ['Q4','Q4_WIDE','I_ARC','Q4_D0']:orbit[a,T.LAW.orbit(k)]+=1
    if a=='I_ARC':spans.append(dict(trial=t,A=len(k['read']),X_span=max(k['geometry']['support_X'])-min(k['geometry']['support_X']),Y_span=max(k['geometry']['support_Y'])-min(k['geometry']['support_Y'])))
    if a in NULL_PARENTS and accepted<nulln//2:
     tic=time.monotonic();pn=null(p);rn=measure(pn);secs['nulls']+=time.monotonic()-tic;pp.append(pn);rr.append(rn)
   for s in sources.values():sf.write(canonical(s)+'\n')
   for p,r in zip(pp,rr):pf.write(canonical(p)+'\n');rf.write(canonical(r)+'\n');counts[r['id']]+=1
   accepted+=1
   if accepted%16==0:
    rf.flush();pf.flush();sf.flush();heartbeat();write(D/(stage.upper()+f'_PROGRESS_PART{slot}.json'),dict(utc=utc(),accepted=accepted,attempted=attempted,counts=dict(counts),seconds=time.monotonic()-start));print('787_PROGRESS',stage,slot,accepted,round(time.monotonic()-start,2),flush=True)
 expected={a:n//2 for a in arms};expected.update({a+'_NULL':nulln//2 for a in NULL_PARENTS})
 if stage=='main':expected['R63_SB3L']=read(D/'MAIN_ALLOCATION.json')['r63n']//2
 rr=[json.loads(l)for l in(folder/'rows.jsonl').open()];validate(rr,expected,stage,read(D/'PLAN_EXPECTATIONS.json')if(D/'PLAN_EXPECTATIONS.json').exists()else None,balanced=stage!='main'or expected['R63_SB3L']==n//2)
 write(D/(stage.upper()+f'_COUNTS_PART{slot}.json'),dict(expected=expected,actual=dict(counts),drops=drops,attempted=attempted,seconds=time.monotonic()-start,components=dict(secs),orbits={str(k):v for k,v in orbit.items()},keys_rejected=0,spans=spans))
 checkpoint(stage+f'_part{slot}',counts=dict(counts),seconds=time.monotonic()-start)
if __name__=='__main__':run(int(sys.argv[1]),sys.argv[2],int(sys.argv[3]))
