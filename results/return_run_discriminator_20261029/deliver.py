"""Compact task-owned delivery receipts; never reads raw research inputs."""
import json
import sys
from pathlib import Path
import run as R
import support as U

def main():
    U.verify();R.clock('delivery before manifest and final checks')
    assert R.read(R.OUT/'VALIDATION.json')['status']=='PASS'
    logs=[R.GEN/'reproduction.log',R.GEN/'reproduction_lf.log']
    lines=logs[-1].read_text().splitlines();result=json.loads(lines[-1])
    assert result['status']=='PASS' and result['byte_identical_files']==11
    replay=Path(result['output']);assert replay.parent==R.GEN
    replay_receipt=R.read(replay/'REPLAY.json');assert replay_receipt['status']=='PASS'
    R.save('REPLAY_CHECK.json',dict(status='PASS',byte_identical=replay_receipt['byte_identical'],
        replay_output=result['output'],replay_receipt_pin=R.pin(replay/'REPLAY.json'),
        historical_protocol_sha256=replay_receipt['historical_protocol_sha256'],csv_newlines='canonical LF'))
    files=[R.pin(R.GEN/'packet_statistics.jsonl')]
    for log in logs:
        files.append(R.pin(log));item=json.loads(log.read_text().splitlines()[-1]);folder=Path(item['output'])
        assert folder.parent==R.GEN
        files.extend(R.pin(p) for p in sorted(folder.iterdir()) if p.is_file())
        files.append(R.pin(folder/'generated/packet_statistics.jsonl'))
    R.save('GENERATED_MANIFEST.json',dict(files=files,regeneration='PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/return_run_discriminator_20261029/reproduce.py',
        bulk_policy='Ignored generated outputs and replay copies; no plaintext/key/output bulk added. Initial task-local Python bytecode moved under generated/initial_pycache; non-scientific cache is not a regeneration input.'))
    code=['freeze.py','counter155.py','run.py','support.py','validate.py','reproduce.py','deliver.py']
    R.save('DELIVERY.json',dict(status='COMPLETE',verdict=R.read(R.OUT/'CENSUS.json')['verdict'],
        code_pins=[R.pin(R.OUT/name) for name in code],protocol_sha256=(R.OUT/'PROTOCOL.sha256').read_text().strip(),
        read_scope='Only committed155 Eye pair table; exact named synthetic packets/manifests/code/notes. No raw Eye, private fixture or scratch traversal.',
        resources='One serial worker and numerical pools1; nice -n10 failed EPERM and command continued at inherited priority. No helper process remains.',
        reproduction='11 scientific outputs byte-identical on complete task-local replay; no new experimental credit.',
        shared_files='No IDEAS, README, AGENTS, map edits/build or other pending-file edits.',
        readable_Eye_text=False,decoding=False,key_fitting=False,recovery_gate_credit=0,
        support_bound=dict(k=17,scope='Independent global mixing and shared source only; not an Eye support bound.')))
    R.clock('delivery final scientific checkpoint')
    print(json.dumps(dict(status='COMPLETE',bulk_files=len(files),scientific_replay_files=11)))

if __name__=='__main__':main()
