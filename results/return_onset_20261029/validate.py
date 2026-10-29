"""Independent NumPy return recount and physical supplied-key replay."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import random
import subprocess
import numpy as np
from common import *
from stage0 import source_cohorts, NAMES

def independent(S):
    counts=np.zeros(64,dtype=np.int64); onsets=[]; paircounts=[]
    for i in range(9):
        for j in range(i+1,9):
            n=min(len(S[i]),len(S[j]));a=np.asarray(S[i][:n]);b=np.asarray(S[j][:n])
            differences=np.flatnonzero(a!=b)
            if not len(differences) or differences[0]==0:continue
            s=int(differences[0]);equal=np.flatnonzero(a[s+1:s+65]==b[s+1:s+65])+1
            counts[equal-1]+=1
            primary=equal[equal<=32]
            if len(primary):onsets.append(int(primary[0]))
            paircounts.append(dict(i=i,j=j,s=s,hits=equal.tolist(),onset=int(primary[0]) if len(primary) else None))
    total=int(counts[:32].sum())
    return dict(lag_counts=counts.tolist(),S2=total,E8=int(counts[:8].sum())/total if total else None,
                P8=sum(o<=8 for o in onsets)/len(onsets) if onsets else None,median_onset=float(np.median(onsets)) if onsets else None,pairs=paircounts)

def main():
    clock('Validation before independent recount and roundtrips')
    from onset import recount
    rng=random.Random(106300000)
    cohorts,auth=source_cohorts()
    saved=[(name,r) for name,rs in cohorts.items() for r in rs]
    selected=rng.sample(saved,16)
    newfiles=[GEN/'pilot_packets.jsonl']+sorted(GEN.glob('screen_*_packets.jsonl'))
    if (GEN/'confirm_packets.jsonl').exists():newfiles.append(GEN/'confirm_packets.jsonl')
    new=[json.loads(line) for path in newfiles for line in read(path).splitlines()]
    chosen=rng.sample(new,min(16,len(new)))
    check=[]
    eye=obj(GEN/'sole_eye_input.json')['messages'];Eye=[eye[n]['values'][1:] for n in NAMES]
    packet_checks=[('Eye',None,Eye)]+[(name,r['trial'],r['S']) for name,r in selected]+[('new',r['trial'],r['S']) for r in chosen]
    for name,trial,S in packet_checks:
        a=independent(S);b=recount(S)
        for k in a:assert a[k]==b[k],(name,trial,k)
        check.append(dict(cohort=name,trial=trial,exact=True))
    expected={(p['i'],p['j']):p['s'] for p in obj(OUT/'EYE_ONSET.json')['profile']['pairs']}
    total=0;doubles=0
    for q in new:
        key=q['key'];readers=key['read'];actions=key['actions']
        assert len(set(key['deck']))==83
        assert list(map(len,q['S']))==[98,102,117,101,136,123,118,119,113]
        for i,(pt,ct) in enumerate(zip(q['pt'],q['S'])):
            deck=key['deck'][:];forward=[];decoded=[]
            for a,y in zip(pt,ct):
                forward.append(deck[readers[a]])
                b=readers.index(deck.index(y));decoded.append(b)
                deck=[deck[p] for p in actions[b]]
            assert forward==ct and decoded==pt
            assert all(0<=y<83 for y in ct)
            doubles+=sum(a==b for a,b in zip(ct,ct[1:]));total+=len(ct)
            for j in range(i+1,9):
                s=next((t for t,(a,b) in enumerate(zip(ct,q['S'][j])) if a!=b),min(len(ct),len(q['S'][j])))
                assert s==expected[i,j]
        assert q['roundtrip_characters']==1027 and q['physical_replay']
    assert doubles==0
    # Same-seed replay only; no fresh draws or changes to accepted outputs.
    replay=[{k:q[k] for k in ['stage','m','L','trial','index']} for q in chosen]
    src=GEN/'validation_replay_jobs.json';src.write_text(json.dumps(replay));dst=GEN/'validation_replay_packets.jsonl'
    remaining=10800-clock('Validation before seed replay')-600
    env=dict(os.environ,TMPDIR=str(GEN/'tmp'),XDG_CACHE_HOME=str(GEN/'cache'),NOITA_DATA_ROOT=str(ROOT),PYTHONDONTWRITEBYTECODE='1')
    with (GEN/'logs/validation_replay.log').open('w') as f:
        subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/'worker.cjs'),'batch',str(src),str(dst),str(time.time()+remaining)],env=env,stdout=f,stderr=subprocess.STDOUT,timeout=remaining,check=True)
    replayed=[json.loads(line) for line in read(dst).splitlines()]
    assert replayed==chosen
    save('VALIDATION.json',dict(status='PASS',independent_recounts=check,saved_packets=16,new_packets=len(chosen),Eye=True,lag_counts_and_E8_P8_exact=True,all_new_roundtrip_packets=len(new),all_new_roundtrip_characters=total,independent_physical_forward_inverse=True,doubles=doubles,all_opening_trees_exact=True,seed_replay_packets=len(chosen),seed_replay_exact=True,authenticated_saved_inputs=auth))
    clock('Validation complete checkpoint')
    print(json.dumps(dict(status='PASS',packets=len(new),characters=total,doubles=doubles,recounts=len(check),seed_replays=len(chosen))))

if __name__=='__main__':main()
