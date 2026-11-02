"""Final delivery seal, called only after all owned search children are joined."""
from common916 import *
from manifest916 import run as manifest

def run():
    used=sum(json.loads(line)['seconds'] for line in (D/'MACHINE.jsonl').read_text().splitlines())
    c=clock('delivery_final_checkpoint',machine_seconds=used,helpers_joined=True)
    assert used<=6000
    write(D/'CLOSE.json',dict(utc=c['utc'],awake_seconds=c['awake_seconds'],charged_numerical_seconds=used,pilot_numerical_seconds=read(D/'PILOT.json')['numerical_seconds'],helpers_joined=True,active_worker_count=0,clock=pin(D/'CLOCK.jsonl'),gate='NOT_RUN_NO_LSTAR',eye_decode_runs=0,scope_exceptions='See ENGINEERING.md; historical opening labels in a user-named reference note and one immediately removed empty temporary placeholder.'))
    manifest(log=False)
if __name__=='__main__':run()
