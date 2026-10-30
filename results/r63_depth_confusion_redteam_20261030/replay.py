import json,pathlib,hashlib,shutil,subprocess,os,time,datetime
from run import D,G,write

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def replay():
    start=time.monotonic();engine=G/'replay_engine_v2';engine.mkdir(exist_ok=False)
    old=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane9/results/r63_depth_confusion_20261030/generated/replay_engine')
    manifest=json.loads((D.parent/'r63_depth_confusion_20261030'/'GENERATED_MANIFEST.json').read_text()); checked=[]
    for item in manifest['files']:
        marker='/generated/replay_engine/'
        if marker not in item['path']:continue
        suffix=item['path'].split(marker,1)[1]
        # Only generator/discovery runtime dependencies and the nine public books.
        # Do not copy historical scientific Python counters or report consumers.
        if not (suffix.startswith('public/') or suffix.endswith('.cjs') or ('/vendor/' in suffix and suffix.endswith('.json'))):continue
        source=old/suffix; assert source.stat().st_size==item['bytes'] and sha(source)==item['sha256'],suffix
        dest=engine/suffix;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,dest);checked.append(suffix)
    shutil.copyfile(G/'replay_jobs.json',engine/'jobs.json')
    env=os.environ.copy();env.update(NOITA_DATA_ROOT=str(engine/'public'),EDIT_NAMESPACE='644000000',TMPDIR=str(G/'tmp'),UV_THREADPOOL_SIZE='1')
    out=G/'replayed_v2.jsonl';t=time.monotonic();subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(engine/'worker621.cjs'),str(engine/'jobs.json'),str(out),str(datetime.datetime(2026,10,30,13,53,57,tzinfo=datetime.timezone.utc).timestamp())],env=env,check=True);seconds=time.monotonic()-t
    expected=[json.loads(s) for s in (G/'expected.jsonl').read_text().splitlines()];actual=[json.loads(s) for s in out.read_text().splitlines()];assert actual==expected and len(actual)==56
    write(D/'REPLAY.json',{'status':'PASS','packets':56,'trials':sorted({p['trial'] for p in actual}),'whole_packet_equality':True,'manifest_checked_files':checked,'node_seconds':seconds,'total_seconds':time.monotonic()-start,'note':'same seeded shared factories, owned empty engine; independent measurements separately in AUDIT.json'})
    print('replay PASS',seconds,flush=True)
if __name__=='__main__':replay()
