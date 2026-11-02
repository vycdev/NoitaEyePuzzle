"""Read-only Stage G snapshots; exact frozen request only on formal completion."""
from arc_tied_935_common import *
import subprocess,argparse

def gate935(tag,allow_submit=False):
    clock('G_'+tag)
    folder=Path('/Users/vycdev/code/NoitaEyePuzzle-longjob-small_key_gate/results/small_key_gate/generated')
    statepath=Path('/Users/vycdev/eyeloop/longjob/state');state=statepath.read_text().strip()
    progress=read(folder/'PROGRESS.json')
    record=dict(label='GATE_STILL_RUNNING',state=state,progress=progress,result_exists=(folder/'RESULT.json').exists(),request_submitted=False)
    if record['result_exists'] and state!='running':
        target=D/'gate_collection'/f'{tag}_CERTIFICATE.json';target.parent.mkdir(parents=True,exist_ok=True)
        tic=time.monotonic();proc=subprocess.run([sys.executable,'-B','scripts/b2_gate_collect928.py','--output',str(target)],capture_output=True,text=True)
        charge('G_collect_'+tag,time.monotonic()-tic)
        record.update(collector_returncode=proc.returncode,certificate=pin(target) if target.exists() else None)
        cert=read(target) if target.exists() else {}
        record.update(certified_label=cert.get('label'),agreement=cert.get('agreement'))
        if proc.returncode or cert.get('label')!='A27_GATE_PASS' or cert.get('agreement') is not True:
            record.update(label='GATE_FAILS',failing_condition=cert or proc.stderr[-3000:])
        elif allow_submit:
            # The exact928 collector certifies RESULT/all9grades/4plants/5nulls;
            # no partial output can satisfy its formal label. Delivery precedes
            # creating the request, as required by928's immutable handoff.
            assert (D/'DELIVERY.json').exists(),'commit and push own code/receipts first'
            assert statepath.read_text().strip()!='running','runner became active'
            payload=(ROOT/'results/b2_eye_job_20261102/REQUEST_PAYLOAD.json').read_bytes()
            target=ROOT/'results/longjob/generated/REQUEST.json'
            if target.exists():assert target.read_bytes()==payload,'different pending request exists'
            else:target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(payload)
            assert target.read_bytes()==payload
            record.update(label='REQUEST_SUBMITTED',request_submitted=True,request=pin(target))
        else:record.update(formal_pass=True,submission_pending_delivery=True)
    write(D/f'GATE_{tag.upper()}.json',record)
    print(canon(dict(tag=tag,label=record['label'],completed_cases=len(progress.get('completed_cases',[])),case=progress.get('current_case'),chunks=progress.get('completed_chunks'))),flush=True)
    return record
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('tag');ap.add_argument('--submit',action='store_true');a=ap.parse_args();gate935(a.tag,a.submit)
