"""Collect explicit input hashes and compact ignored-bulk commitments."""
from common import *

def main():
    clock('Delivery before provenance and preservation audit')
    records=[json.loads(line) for line in (GEN/'reads.jsonl').read_text().splitlines()]
    for path in sorted(GEN.glob('*.IO.json')):
        for row in obj(path).get('files',[]):
            if isinstance(row,dict):records.append(row)
    # Audit all executed task scripts and the required map/test/artifact inputs.
    paths=list(OUT.glob('*.py'))+list(OUT.glob('*.cjs'))+[ROOT/'scripts/check_artifact_budget.py',ROOT/'scripts/build_research_map.py',ROOT/'tests/test_research_map.cjs',ROOT/'web/research-map.js',ROOT/'web/research-map.template.html',ROOT/'web/research-map.css']
    for path in paths:
        if path.exists():records.append(pin(path))
    records += [json.loads(line) for line in (GEN/'reads.jsonl').read_text().splitlines()]
    unique={ (x['path'],x['sha256'],x['bytes']):x for x in records }
    mutable={str((ROOT/'notes/IDEAS.md').resolve()),str((ROOT/'data/research-map.json').resolve()),str((ROOT/'research-map.html').resolve()),str((ROOT/'notes/RETURN_ONSET_20261029.md').resolve())}
    preserved=[]
    for row in unique.values():
        path=Path(row['path'])
        assert '/scratch/' not in str(path) and '/static_label_bias_20261029/' not in str(path) and '/differential_rejoin_20261029/' not in str(path)
        if path.is_relative_to(OUT) or str(path) in mutable or not path.exists():continue
        b=path.read_bytes()
        assert hashlib.sha256(b).hexdigest()==row['sha256'] and len(b)==row['bytes'],str(path)
        preserved.append(str(path))
    for row in obj(OUT/'FRESH_SEAL.json')['files'].values():
        assert hashlib.sha256(Path(row['path']).read_bytes()).hexdigest()==row['sha256']
    for row in obj(OUT/'IMPLEMENTATION_COMMITMENT.json')['pins']:
        assert hashlib.sha256(Path(row['path']).read_bytes()).hexdigest()==row['sha256']
    assert hashlib.sha256((OUT/'PROTOCOL.json').read_bytes()).hexdigest()==(OUT/'PROTOCOL.sha256').read_text().strip()
    save('PROVENANCE.json',dict(scope='Explicit research/code/source/documentation reads; standard runtime libraries and Git internals excluded. Multiple hashes for mutable task outputs are retained as read snapshots.',files=sorted(unique.values(),key=lambda x:(x['path'],x['sha256'])),external_input_preservation='PASS',preserved_external_files=sorted(set(preserved)),frozen_protocol_fresh_seal_and_implementation='PASS',other_clones_read_only=True,forbidden_step104_105_research_directories_accessed=False,Eye_access='One raw read after freeze; schema-only inspection and cached frozen statistic/validation use; no other Eye computation',recovery_gate_credit=0))
    manifest=[]
    for path in sorted(GEN.rglob('*')):
        if path.is_file():
            b=path.read_bytes();manifest.append(dict(path=str(path.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))
    save('GENERATED_MANIFEST.json',dict(files=manifest,total_bytes=sum(x['bytes'] for x in manifest),ignored_bulk_only=True))
    clock('Delivery provenance/preservation checkpoint')
    print(json.dumps(dict(input_snapshots=len(unique),preserved_external_files=len(set(preserved)),generated_files=len(manifest),generated_bytes=sum(x['bytes'] for x in manifest))))

if __name__=='__main__':main()
