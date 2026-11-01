import faulthandler
faulthandler.enable()
print('ENTRY step806 independent rebuild comparison and preservation checks',flush=True)
import hashlib,json,sys,time,resource
from pathlib import Path
import historical806
D=Path(__file__).resolve().parent

def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()

main=D/'generated'/'main';rebuild=D/'generated'/'rebuild'
left={str(p.relative_to(main)):p for p in main.rglob('*') if p.is_file()}
right={str(p.relative_to(rebuild)):p for p in rebuild.rglob('*') if p.is_file()}
assert set(left)==set(right)
matches=[]
for name,path in sorted(left.items()):
    assert path.read_bytes()==right[name].read_bytes(),name
    matches.append({'path':name,'bytes':path.stat().st_size,'sha256':digest(path)})
seal=json.loads((D/'INDEPENDENT_SEAL.json').read_text())
for entry in seal['files']:
    path=D/entry['path']
    if entry['path']=='generated/extraction.jsonl':
        raw=(D/'PRESEAL_EXTRACTIONS.jsonl').read_bytes()
        assert path.read_bytes().startswith(raw)
        assert hashlib.sha256(raw).hexdigest()==entry['sha256']
    else:assert digest(path)==entry['sha256'],entry['path']
pilot_seal=json.loads((D/'PILOT_SEAL.json').read_text())
for entry in pilot_seal['files']:assert digest(D/entry['path'])==entry['sha256'],entry['path']
# Reauthenticate all exact historical source files, without imports or mains.
g,prob,source=historical806.load()
assert digest(D.parent/'delayed_rung_reissue_20261101'/'source_model795.py')==json.loads((D/'PREPARATION.json').read_text())['generator_sha256']
launches=[json.loads(line) for line in (D/'RUNTIME.jsonl').read_text().splitlines()]
assert all(row['collected'] for row in launches)
parent=sum(json.loads(line)['cpu_seconds'] for line in (D/'CONTROLLER_CPU.jsonl').read_text().splitlines())
used=sum(row['child_cpu_seconds'] for row in launches)+parent+10
assert used<900
records=json.loads((main/'records.json').read_text())
domain_rows=pilot_seal['original_domain_checks']
result={'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),
        'whole_task_label':'FAILED_CONTROL',
        'source_mathematical_subresult':'SOURCE_SUPPORT_EQUIVALENCE',
        'qualification':'The first postseal source_bounds extraction displayed unused helpers, violating needed-definitions-only discipline. It was after the independent seal; no preseal unlisted scientific exposure, no unused helper or historical main execution. Narrow name-denying extraction and all scientific controls preceded pilot. The procedural breach is retained, not cured or relabelled as a clean whole-task pass.',
        'preseal_unlisted_exposure':False,'preseal_denials':3,'postseal_denials':3,
        'compared_files':matches,'byte_identical_file_count':len(matches),
        'all_independent_and_pilot_seals_preserved':True,
        'legal_domain_records_checked':sum(row['legal_original_geometry'] for row in domain_rows),
        'invalid_N10_records_rejected':sum(not row['legal_original_geometry'] for row in domain_rows),
        'source_witnesses_per_pass':sum(f['expected'] for f in records),
        'direct_source_zero_certificates_per_pass':sum(not f['expected'] for f in records),
        'all_children_collected':True,'collected_attempts':len(launches),
        'child_cpu_seconds':sum(row['child_cpu_seconds'] for row in launches),
        'controller_cpu_seconds_recorded':parent,'conservative_early_and_closeout_allowance_seconds':10,
        'inclusive_cpu_conservative_seconds_at_finalize':used,
        'no_readable_Eye_text':True,'recovery_credit':0,'historical_faults':0,
        'self_cpu_seconds':resource.getrusage(resource.RUSAGE_SELF).ru_utime+resource.getrusage(resource.RUSAGE_SELF).ru_stime}
(D/'FINAL_LABEL.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k!='compared_files'},indent=2))
