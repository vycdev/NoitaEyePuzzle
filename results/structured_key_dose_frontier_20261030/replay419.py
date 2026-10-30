"""Deterministic reconstruction of sealed streams, no fresh draws or regrading.
Usage: absolute-venv-python replay419.py generated/NEW_REPLAY_SUBDIR
Never overwrites historical data. Independent of expired scientific stage clock.
"""
from study419 import *
def main():
    try:os.nice(10)
    except OSError:pass
    target=Path(sys.argv[1]).resolve();assert GEN in target.parents and not target.exists();target.mkdir(parents=True)
    checkpins();checkpins('SAMPLER_SEAL.json');checkpins('EXECUTION_SEAL.json');out=[]
    for tag in ['rehearsal','pilot']:
        p=read(tag.upper()+'_PROTOCOL.json');arms=p['arms'];trials=p['trials']
        jobs=[dict(id=a,trial=t,stage=tag,control=False,make_null=True) for t in trials for a in arms]
        src=target/(tag+'_jobs.json');dst=target/(tag+'_packets.jsonl');src.write_text(json.dumps(jobs)+'\n')
        with (target/(tag+'.log')).open('w') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/'worker419.cjs'),str(src),str(dst),str(time.time()+600)],env=env(),cwd=ROOT,stdout=f,stderr=f,check=True,timeout=600)
        qs=rows(dst);ss=[score(q) for q in qs];sp=target/(tag+'_scores.jsonl');stream(sp,ss)
        for a,b in zip([pin(dst),pin(sp)],read(tag.upper()+'_CLOSED_SEAL.json')['pins']):assert all(a[k]==b[k] for k in ['bytes','sha256'])
        val=validate(qs,ss,[a for a in arms if a!='K0'],trials);assert finalizer(ss,[a for a in arms if a!='K0'])==read('REHEARSAL_FINALIZED.json' if tag=='rehearsal' else 'PILOT.json')
        out.append(dict(stage=tag,records=len(qs),byte_identical=True,physical_characters=val['physical_characters']))
    result=dict(status='PASS',deterministic_replay_only=True,stages=out)
    (target/'REPLAY.json').write_text(json.dumps(result,indent=2)+'\n');save('CLOSEOUT_REPLAY.json',result)
if __name__=='__main__':main()
