print('788_COHORT_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from adapter788 import *
from decision788 import *
def run(slot,stage,n):
 checkpoint(stage+f'_before_part{slot}',n=n)
 if stage!='rehearsal':assert state()['controls_done']and(D/'PRECOHORT_SEAL.json').exists()
 folder=G/stage/f'part{slot}';folder.mkdir(parents=True,exist_ok=True);assert not(folder/'rows.jsonl').exists(),'preserve rows'
 built=read(D/'BUILD_STATUS.json')['built']
 arms=[a for a in PRIMARY if built[a]]+(['K0_W1','R63_W2']if stage=='pilot'else[])+([a for a in REPORT if built[a]]if stage=='rehearsal'else[])
 nulln=8 if stage=='rehearsal'else 64 if stage=='pilot'else read(D/'MAIN_ALLOCATION.json')['nulln']
 base={'rehearsal':788010000,'pilot':788100000,'main':788200000}[stage]
 start=time.monotonic();accepted=attempted=0;counts=Counter();drops=[];kc={};secs=Counter();orbits=defaultdict(Counter);spans=[];attempts=defaultdict(list);guards=Counter()
 with(folder/'rows.jsonl').open('x')as rf,(folder/'packets.jsonl').open('x')as pf,(folder/'sources.jsonl').open('x')as sf:
  while accepted<n//2:
   assert elapsed()<12600,'delivery reserve'
   i=2*attempted+slot;t=base+i
   tic=time.monotonic();sources={}
   # Global filter precedes any key construction or encoder call for a trial.
   for a in arms:
    name=kind(a)
    if name not in sources and name not in ['LF','LP']:sources[name]=source(t,i,a)
   secs['sources']+=time.monotonic()-tic
   bad={k:T.no24(s['pt'])for k,s in sources.items()if T.no24(s['pt'])is not None};attempted+=1
   if bad:drops.append(dict(trial=t,index=i,type='SOURCE_NO24',bad=bad,all_cells=True,encoder_calls=0));continue
   if t not in kc:
    jobs=[dict(trial=t,index=i,A=len(T.S.book_for(i)['alphabet']),mapfree=stage=='rehearsal',skip_dials=True)]
    tic=time.monotonic();kc.update(keys(jobs,folder/f'keys{attempted}'));secs['keys']+=time.monotonic()-tic
   basekeys=kc[t]['keys']
   if stage=='rehearsal':
    for name in ['LF','LP']:sources[name]=mapfree_source(kc[t]['sources'][name],t,i,name)
   rr=[];pp=[]
   for a in arms:
    k=makekey(a,basekeys,t);auditkey(a,k);s=sources[kind(a)];tic=time.monotonic();p=packet(s,k,a,stage);r=measure(p);secs['originals']+=time.monotonic()-tic
    assert not r['doubles'],('NO_DOUBLE',a,t);pp.append(p);rr.append(r);guards[a]+=p.get('guards',0)
    if a.startswith('K0A'):
     orbits[a][str(sorted(map(len,k['dial']['cycles'])))]+=1;attempts[a].extend(k['core_attempts']);spans.append(dict(trial=t,id=a,orbit_spans=orbit_spans(k),cycles=sorted(map(len,k['dial']['cycles']))))
    elif a in ['I_ARC','I_ARC_RB','I_SCAT']:
     z=k['geometry'];spans.append(dict(trial=t,id=a,A=len(k['read']),X_span=max(z['support_X'])-min(z['support_X']),Y_span=max(z['support_Y'])-min(z['support_Y'])))
    if a in NULL_PARENTS and accepted<nulln//2:
     pn=null(p);rn=measure(pn);assert not rn['doubles'];pp.append(pn);rr.append(rn)
   for s in sources.values():sf.write(canonical(s)+'\n')
   for p,r in zip(pp,rr):pf.write(canonical(p)+'\n');rf.write(canonical(r)+'\n');counts[r['id']]+=1
   accepted+=1
   if accepted%16==0:
    rf.flush();pf.flush();sf.flush();heartbeat();write(D/(stage.upper()+f'_PROGRESS_PART{slot}.json'),dict(utc=utc(),accepted=accepted,attempted=attempted,counts=dict(counts),seconds=time.monotonic()-start));print('788_PROGRESS',stage,slot,accepted,round(time.monotonic()-start,2),flush=True)
 expected={a:n//2 for a in arms};expected.update({a+'_NULL':nulln//2 for a in NULL_PARENTS if built[a]})
 rr=[json.loads(l)for l in(folder/'rows.jsonl').open()];validate(rr,expected,stage,read(D/'PLAN_EXPECTATIONS.json')if(D/'PLAN_EXPECTATIONS.json').exists()else None)
 path=folder/'geometry.json';write(path,dict(orbits={a:dict(c)for a,c in orbits.items()},spans=spans,attempts={a:v for a,v in attempts.items()},guards=dict(guards)))
 write(D/(stage.upper()+f'_COUNTS_PART{slot}.json'),dict(expected=expected,actual=dict(counts),drops=drops,attempted=attempted,seconds=time.monotonic()-start,components=dict(secs),geometry_path=str(path.relative_to(ROOT)),geometry_sha256=filehash(path),keys_rejected=0))
 checkpoint(stage+f'_part{slot}',counts=dict(counts),seconds=time.monotonic()-start)
if __name__=='__main__':run(int(sys.argv[1]),sys.argv[2],int(sys.argv[3]))
