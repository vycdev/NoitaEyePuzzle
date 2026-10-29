"""Regenerate the exact pilot from frozen jobs into a new owned ignored path."""
from common import *
import run

def main():
    run.verify_seal()
    destination=GEN/'regenerated_pilot_packets.jsonl'
    assert not destination.exists(),'keep prior replay: choose a new task-owned filename'
    with (GEN/'regeneration.log').open('x') as f:
        subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/'worker.cjs'),'draw',str(GEN/'pilot_jobs.json'),str(destination),str(time.time()+3600)],env=env(),cwd=ROOT,stdout=f,stderr=f,check=True,timeout=3600)
    expected=read('PILOT_CLOSED_OUTPUT.json')['packet_pin']
    actual=pin(destination);assert all(actual[k]==expected[k] for k in ['sha256','bytes'])
    print(json.dumps(dict(status='PASS',exact_packet_hash=actual['sha256'],packets=96)))

if __name__=='__main__':main()
