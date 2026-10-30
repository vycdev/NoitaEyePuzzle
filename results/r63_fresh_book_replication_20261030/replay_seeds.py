"""Replay the frozen eight main pairs into NEW owned storage, without a main rerun."""
from common import *
import argparse,subprocess
import instrument as I
import physical as P

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--dest',required=True);args=parser.parse_args()
    dest=pathlib.Path(args.dest).resolve();assert dest.is_relative_to(G.resolve()),'owned generated storage only';dest.mkdir()
    protocol=get(D/'PROTOCOL.json');put(dest/'jobs.json',protocol['regenerate'])
    # Reproduction has a fresh measured execution clock; scientific seeds and
    # factory/corpus pins remain the committed historical ones.
    start=time.monotonic();deadline=time.time()+600
    with (dest/'worker.log').open('x') as log:
        result=subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'worker.cjs'),'regeneration',str(dest/'jobs.json'),str(dest/'packets.jsonl'),str(deadline)],env={**os.environ,'UV_THREADPOOL_SIZE':'1'},stdout=log,stderr=subprocess.STDOUT,timeout=600)
    assert result.returncode==0
    made=list(lines(dest/'packets.jsonl'));assert len(made)==16
    for p in made:P.verify(p);I.measure(p)
    manifest=get(D/'GENERATED_MANIFEST.json');expected=next(x for x in manifest['files'] if x['path']=='generated/main/seed_regeneration/packets.jsonl')
    assert sha(dest/'packets.jsonl')==expected['sha256'] and (dest/'packets.jsonl').stat().st_size==expected['bytes'],'complete-object seed replay differs'
    put(dest/'REPLAY.json',dict(status='PASS',blocks=8,objects=16,complete_jsonl_sha256=expected['sha256'],seconds=time.monotonic()-start))
    print('PASS:16 complete original objects and both physical directions')

if __name__=='__main__':main()
