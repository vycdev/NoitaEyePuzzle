"""Task-local documentation and delivery integrity checks; no research inputs."""
import ast
import hashlib
import json
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parent
REPO=ROOT.parents[1]
REPORT=REPO/'notes/QUEUED_OCCUPANCY_LAW_INDEPENDENT_CHECK_20261030.md'
PENDING=REPO/'notes/pending/step635_IDEAS_ROWS.md'


def main():
    result=json.loads((ROOT/'SUMMARY.json').read_text())
    full=json.loads((ROOT/'FULL.json').read_text())
    consumer=json.loads((ROOT/'CONSUMER.json').read_text())
    expected=dict(keys=3924,records=23544,suffix_prefix_visits=9966960,
        maximal_suffix_paths=5085504,prehistory_fork_roots=102024,
        rational_cells=219744,integer_lag_rows=109872,doubles=0,state_errors=0)
    assert full['totals']==expected
    assert result['verdict']=='AGREES_FINITE' and result['missing_cells']==0
    assert result['discrepancies']==consumer['discrepancies']==0
    assert consumer['pass_all']
    assert full['keys_by_n']=={'7':324,'9':3600}
    matching=json.loads((ROOT/'MATCHINGS.json').read_text())
    assert len(matching)==8 and sum(row['ordered_pairs'] for row in matching)==382
    controls=json.loads((ROOT/'CONTROLS.json').read_text())
    assert len(controls['mutations'])==4 and len(controls['writer_fixtures'])==5
    source_commitment=json.loads((ROOT/'RETAINED_PIPELINE_SOURCE.json').read_text())
    for row in source_commitment['files']:
        path=ROOT/row['path']
        assert path.stat().st_size==row['bytes']
        assert hashlib.sha256(path.read_bytes()).hexdigest()==row['sha256']
    for path in ROOT.glob('*.py'):
        ast.parse(path.read_text(),filename=str(path))
    links=0
    for path in (REPORT,PENDING,ROOT/'PROOF.md',ROOT/'REPRODUCE.md',ROOT/'SUMMARY.md'):
        content=path.read_text()
        for target in re.findall(r'\]\(([^)]+)\)',content):
            if '://' in target or target.startswith('#'):
                continue
            assert (path.parent/target.split('#')[0]).resolve().exists(),(str(path),target)
            links+=1
    assert 'AGREES_FINITE' in REPORT.read_text()
    assert 'step635' in PENDING.read_text()
    manifests=json.loads((ROOT/'GENERATED_MANIFEST.json').read_text())
    for row in manifests:
        path=ROOT/row['path']
        assert path.stat().st_size==row['bytes']
        with path.open('rb') as stream:
            assert hashlib.file_digest(stream,'sha256').hexdigest()==row['sha256']
    print(json.dumps(dict(pass_all=True,local_links=links,manifest_files=len(manifests),
        exact_coverage_fields=len(expected),shared_map_build_run=False)))


if __name__=='__main__':
    main()
