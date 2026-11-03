#!/usr/bin/env python3
"""Results-only queue writer plus B2's path-only cold-collector handoff."""
from a27_eye957_common import *
import ast

def main():
    checkpoint('cold_queue_before');started=time.monotonic()
    original=ROOT/'scripts/a27_speed946_v3collect.py'
    adapter=ROOT/'scripts/a27_eye957_v3collect.py'
    expected=original.read_text().replace("books = folder / 'generated/books'","books = G / 'books'").replace("self.base = read(folder / 'generated/CALIBRATION.json')['rules']['27']","self.base = read(G / 'CALIBRATION.json')['rules']['27']")
    assert adapter.read_text()==expected,'ONLY_TWO_STORAGE_PATHS_MAY_DIFFER'
    before=ast.parse(original.read_text());after=ast.parse(adapter.read_text())
    a=next(n for n in before.body if isinstance(n,ast.ClassDef) and n.name=='Readability')
    b=next(n for n in after.body if isinstance(n,ast.ClassDef) and n.name=='Readability')
    for name in ['features','accepts']:
        x=next(n for n in a.body if isinstance(n,ast.FunctionDef) and n.name==name)
        y=next(n for n in b.body if isinstance(n,ast.FunctionDef) and n.name==name)
        assert ast.dump(x,include_attributes=False)==ast.dump(y,include_attributes=False)
    proof=dict(label='PATH_ONLY_EQUIVALENCE_PASS',original_sha256=sha(original),adapter_sha256=sha(adapter),changed_paths=['generated/books -> owned G/books','generated/CALIBRATION.json -> owned G/CALIBRATION.json'],computational_source_otherwise_byte_identical=True,feature_and_acceptance_asts_identical=True)
    save(R/'COLD_COLLECTOR_EQUIVALENCE.json',proof)
    from a27_eye957_queue import main as queue
    queue()
    summary=read(R/'QUEUE_SUMMARY.json')
    for rule in summary['rules']:
        path=R/f'REQUEST_DRAFT_{rule}.json';draft=read(path)
        receipt=read(R/f'OFFLINE_CLI_{rule}.json')
        assert receipt['label']=='OFFLINE_FROZEN_CLI_ONE_SHARD_PASS' and receipt['spawned_worker'] and receipt['worker_cache_root_verified']
        for key in ['gate_invocation','collector_invocation']:
            draft[key]=draft[key].replace('a27_eye957_slot.py','a27_eye957_slot_v2.py')
        draft['command']=[s.replace('a27_eye957_slot.py','a27_eye957_slot_v2.py')for s in draft['command']]
        draft['offline_receipt']=receipt
        draft['owned_launcher_pins']={str(p.relative_to(ROOT)):sha(p)for p in [ROOT/f'scripts/a27_eye957_{name}.py'for name in ['slot','slotcommon','slot_v2','v3collect','offline_cli','provision','package']]}
        draft['provisioning_gate_root_must_be_fresh']=True
        draft['provisioning_command']=[sys.executable,'-B','scripts/a27_eye957_provision.py','--request',f'results/a27_eye_run_957_20261103/REQUEST_DRAFT_{rule}.json','--destination',f'results/a27_eye_run_957_20261103/generated/slot_{rule}','--cache','results/a27_eye_run_957_20261103/generated/books']
        for book in draft['books']:book['sandbox_destination']=f'results/a27_eye_run_957_20261103/generated/slot_{rule}/books/'+book['name']
        draft['offline_invocation']=f"{sys.executable} -B scripts/a27_eye957_offline_cli.py --rule {rule} --root {receipt['root']}"
        draft['job_sandbox']+=' Use slot_v2 for all rules: it executes every frozen946 program source byte unchanged in the owned entry module so spawn children inherit the owned cache alias. A runpy-only entry can lose that alias in a cold spawned child.'
        if rule=='B2':
            assert receipt['independent_v3_agrees'] and not receipt['network_attempts']
            draft['readability_collector_adapter']=proof
            draft['follow_on_eye_contract']['independent_scorer_storage']='Before any B2 gate audit or947 validation/runner recount, install the path-only a27_eye957_v3collect module under the a27_speed946_v3collect import name after redirecting common.G. All v3 mathematics and thresholds are unchanged; cold offline agreement is independently checked.'
            draft['job_sandbox']+=' B2 independent scoring uses the owned copy redirecting exactly two storage paths; no historical generated cache is needed or written.'
        save(path,draft)
    with (R/'QUEUE957_A27.md').open('a') as f:
        f.write('\nCold slot entry: every draft uses slot_v2, which executes the frozen946 CLI source byte-for-byte while keeping the owned entry filename for spawn. This preserves the owned cache aliases in spawned workers. Each exact offline_cli invocation denies networking and Path.open/builtin access to the historical946 generated cache, executes one full-width engineering shard through the unchanged946 CLI and its spawned worker, independently collects it as TEST_ONLY and physically re-encrypts every accepted key. These controls earn no gate credit.\n\nB2 independent-collector correction: the unchanged946 collector imports a path-only957 copy of its independent v3 scorer. Only generated/books and generated/CALIBRATION paths move to owned storage; every other source byte and all feature/acceptance ASTs are identical. COLD_COLLECTOR_EQUIVALENCE.json pins both files. B2 follow-on947 audits need the same storage alias before import.\n')
    with (R/'QUEUE957_A27.md').open('a') as f:
        f.write('\nProvisioning: stage the listed SHA-pinned public files in generated/books, then run each draft provisioning_command to copy only those files into slot_RULE/books. The helper verifies every SHA before and after copying. Never copy the offline test gate, engineering manifest or answers into a real gate root. Offline test fixtures are isolated from the real slot roots.\n')
    charge('cold_queue_wrapper',time.monotonic()-started);checkpoint('cold_queue_complete')

if __name__=='__main__':main()
