print('784_COHORT_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from adapter784 import *
from decision784 import *
import subprocess
import adapter784 as _adapter, importlib
importlib.reload(_adapter)
_adapter.refresh_runtime()
from adapter784 import *
def keys(jobs,folder):
    folder.mkdir(parents=True,exist_ok=True);j=folder/'jobs.json';out=folder/'keys.jsonl';write(j,jobs)
    if not out.exists():
        tag=folder.parent.name+'_'+folder.name
        with (folder/'launch.log').open('wb') as log:
            r=subprocess.run([str(G/'watch784'),tag,'240',str(D/'keyexec784.py'),str(j),str(out),str(folder/'pins.json')],stdin=subprocess.PIPE,stdout=log,stderr=subprocess.STDOUT)
        assert r.returncode==0,('keyexec',r.returncode,(folder/'launch.log').read_text()[-1000:])
    return {r['trial']:r for r in map(json.loads,out.open())}
def run(slot,stage,n):
    assert state()['controls_done'] and (D/'PRECOHORT_SEAL.json').exists(),'cohort blocked on precontrols'
    checkpoint(stage+f'_before_part{slot}',n=n)
    start=time.monotonic();folder=G/stage/f'part{slot}';folder.mkdir(parents=True,exist_ok=True)
    assert not (folder/'rows.jsonl').exists(),'preserve prior cohort'
    arms=QS+REFS+(['K0_W1','R63_W2'] if stage=='pilot' else [])
    nulln=64 if stage=='pilot' else read(D/'MAIN_ALLOCATION.json')['nulln']
    base=784100000 if stage=='pilot' else 784200000
    counts=Counter();drops=[];attempted=0;accepted=0;secs=Counter();keys_cache={};orbit=Counter()
    with (folder/'rows.jsonl').open('x') as rf,(folder/'packets.jsonl').open('x') as pf,(folder/'sources.jsonl').open('x') as sf:
        while accepted<n//2:
            assert time.time()-datetime.datetime.fromisoformat('2026-10-31T22:01:36+00:00').timestamp()<11700,'validation and delivery reserve'
            i=2*attempted+slot;t=base+i
            if t not in keys_cache:
                jobs=[dict(trial=base+2*j+slot,index=2*j+slot,A=len(T.S.book_for(2*j+slot)['alphabet'])) for j in range(attempted,attempted+256)]
                tic=time.monotonic();keys_cache.update(keys(jobs,folder/f'keys{attempted}'));secs['keys']+=time.monotonic()-tic
            tic=time.monotonic();sources={kind:source(t,i,kind) for kind in ['SB3L','F1L']+(['W1','W2'] if stage=='pilot' else [])};secs['source']+=time.monotonic()-tic
            bad={kind:T.no24(s['pt']) for kind,s in sources.items() if T.no24(s['pt']) is not None};attempted+=1
            if bad:drops.append(dict(trial=t,index=i,type='SOURCE_NO24',bad=bad,all_cells=True,encoder_calls=0));continue
            rr=[];pp=[];basekeys=keys_cache[t]['keys']
            for a in arms:
                kind='SB3L' if a.startswith('Q') or a=='R63_SB3L' else 'F1L' if a=='K0_F1L' else 'W1' if a=='K0_W1' else 'W2'
                s=sources[kind];tic=time.monotonic()
                k=makekey(int(a[1]),basekeys,t) if a.startswith('Q') else basekeys['K0' if a.startswith('K0') else 'R_6_3']
                if a.startswith('Q'):orbit[a,T.LAW.orbit(k)]+=1
                q=packet(s,k,a,stage);r=measure(q);r['slip_q']=q['slip_q'];secs['originals']+=time.monotonic()-tic
                assert not r['doubles'],('NO_DOUBLE',a,t);pp.append(q);rr.append(r)
                if a.startswith('Q') and accepted<nulln//2:
                    tic=time.monotonic();qn=T.null780(q);qn['slip_q']=q['slip_q'];rn=measure(qn);rn['slip_q']=q['slip_q'];secs['nulls']+=time.monotonic()-tic
                    pp.append(qn);rr.append(rn)
            for s in sources.values():sf.write(canonical(s)+'\n')
            for q,r in zip(pp,rr):pf.write(canonical(q)+'\n');rf.write(canonical(r)+'\n');counts[r['id']]+=1
            accepted+=1
            if accepted%32==0:
                rf.flush();pf.flush();sf.flush();heartbeat()
                write(D/(stage.upper()+f'_PROGRESS_PART{slot}.json'),dict(utc=utc(),accepted=accepted,attempted=attempted,counts=dict(counts),seconds=time.monotonic()-start))
                print('784_PROGRESS',stage,slot,accepted,round(time.monotonic()-start,2),flush=True)
    expected={a:n//2 for a in arms};expected.update({a+'_NULL':nulln//2 for a in QS})
    rr=[json.loads(l) for l in (folder/'rows.jsonl').open()];validate(rr,expected,stage)
    write(D/(stage.upper()+f'_COUNTS_PART{slot}.json'),dict(expected=expected,actual=dict(counts),drops=drops,attempted=attempted,seconds=time.monotonic()-start,components=dict(secs),orbits={str(k):v for k,v in orbit.items()},keys_rejected=0))
    checkpoint(stage+f'_part{slot}',accepted=accepted,counts=dict(counts),seconds=time.monotonic()-start)
if __name__=='__main__':run(int(sys.argv[1]),sys.argv[2],int(sys.argv[3]))
