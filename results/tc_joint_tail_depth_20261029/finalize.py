"""Seal the mandatory power-stop status and task-local bulk manifest."""
import sys
sys.dont_write_bytecode=True
import hashlib
import json
import re
from pathlib import Path
import study as S


def run():
    S.clock('before final delivery checks')
    p=json.loads((S.OUT/'PILOT.json').read_text())
    v=json.loads((S.OUT/'VALIDATION.json').read_text())
    assert p['status']=='STOP_TOO_WEAK' and v['status']=='PASS'
    assert not p['family_contrasts'][0]['pass_'] and p['family_contrasts'][1]['pass_']
    assert not p['Eye_evaluated'] and v['no_Eye_evaluation']
    freeze=json.loads((S.OUT/'FREEZE.json').read_text())
    assert hashlib.sha256((S.OUT/'PROTOCOL.md').read_bytes()).hexdigest()==freeze['protocol_sha256']
    S.save('STATUS.json',dict(status='STOP_TOO_WEAK',
        stages={'1_preregister':'COMPLETE','2_power':'COMPLETE_FAILED',
                '3_Eye_joint_and_decomposition':'NOT_RUN_RULE_FORBIDS',
                '4_direction_and_paired_pilot':'NOT_RUN_RULE_FORBIDS'},
        binding_pvalues={'121':None,'141':None,'166':None},
        driving_Eye_scalar_combination=None,knob_direction=None,new_pairs_generated=0,
        stopping_rule='Task: If it cannot, stop and report. Protocol: either family contrast failure stops before main.',
        data_available=True,raw_Eye_reads=0,Eye_pair_table_reads=0,Eye_depth_evaluations=0,
        readable_text=False,new_cipher_signal=False,recovery_gate_credit=0,
        shared_ledgers_edited=False))
    generated=[]
    for path in sorted(S.GEN.iterdir()):
        if path.is_file():
            b=path.read_bytes();generated.append(dict(path=str(path.relative_to(S.ROOT)),
                 bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))
    S.save('GENERATED_MANIFEST.json',dict(files=generated,
        total_bytes=sum(x['bytes'] for x in generated),regeneration='REPRODUCE.md',
        content='Saved synthetic scalar rows and pilot numeric arrays only; no Eye arrays or plaintext dumps.'))
    code=[]
    for name in ('depth.py','study.py','validate.py','finalize.py','PROTOCOL.md'):
        b=(S.OUT/name).read_bytes();code.append(dict(path=name,bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))
    S.save('CODE_PINS.json',code)
    links=[]
    for path in (S.ROOT/'notes/TC_JOINT_TAIL_DEPTH_20261029.md',
                 S.ROOT/'notes/pending/step200_IDEAS_ROWS.md'):
        for target in re.findall(r'\]\(([^)]+)\)',path.read_text()):
            assert (path.parent/target).exists(),(path,target)
            links.append(dict(source=str(path.relative_to(S.ROOT)),target=target,status='PASS'))
    S.save('DELIVERY_CHECKS.json',dict(status='PASS',local_links=len(links),
        protocol_hash_unchanged=True,source_scope='Task-owned files only',
        scientific_checks='VALIDATION.json; no regraded or replaced pilot'))
    S.clock('final delivery checkpoint')


if __name__=='__main__':run()
