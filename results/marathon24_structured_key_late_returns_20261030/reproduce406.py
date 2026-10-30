"""Deterministically regenerate sealed streams, never fresh scientific trials.

Usage: absolute-venv-python reproduce406.py generated/replay_name
Destination must be a new subdirectory of this task's ignored generated tree.
It regenerates from compact committed trial protocols, so prior bulk is optional.
"""
from study406 import *
def main():
    try:os.nice(10)
    except OSError:pass
    dest=Path(sys.argv[1]).resolve();assert GEN in dest.parents and not dest.exists();dest.mkdir(parents=True)
    # Compare immutable scientific code/input pins without the historical run clock.
    for name in ['CORE_SEAL.json','SAMPLER_SEAL.json','EXECUTION_SEAL.json']:checkpins(name)
    result=[]
    for name in ['rehearsal','pilot']:
        protocol=read(name.upper()+'_PROTOCOL.json');arms=protocol['arms'];trials=protocol['trials']
        jobs=[dict(id=a,trial=t,stage=name,control=False,make_null=True) for t in trials for a in arms]
        src=dest/(name+'_jobs.json');dst=dest/(name+'_packets.jsonl');src.write_text(json.dumps(jobs)+'\n')
        with (dest/(name+'.log')).open('w') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/'worker406.cjs'),str(src),str(dst),str(time.time()+1200)],env=env(),cwd=ROOT,stdout=f,stderr=f,check=True,timeout=1200)
        qs=rows(dst);ss=[score(q) for q in qs];sp=dest/(name+'_scores.jsonl');stream(sp,ss)
        for actual,want in zip([pin(dst),pin(sp)],read(name.upper()+'_CLOSED_SEAL.json')['pins']):assert all(actual[k]==want[k] for k in ['bytes','sha256'])
        validate(qs,ss,[a for a in arms if a!='K0'],trials)
        reference='REHEARSAL_FINALIZED.json' if name=='rehearsal' else 'PILOT.json'
        assert finalizer(ss,[a for a in arms if a!='K0'])==read(reference)
        result.append(dict(stage=name,packets=len(qs),byte_identical=True))
    (dest/'REPLAY.json').write_text(json.dumps(dict(status='PASS',deterministic_replay_only=True,stages=result),indent=2)+'\n')
    print(json.dumps(result))
if __name__=='__main__':main()
