from common801 import *
checkpoint('stage1_definitions_before')
assert read(D/'WATCH_CONTROL.json')['pass']
files = [
 'notes/JOINT_SOURCE_CENSUS_20261101.md','notes/JOINT_SOURCE_FILTER_20261101.md',
 'notes/MAP_FREE_SOURCE_AUDIT_20261101.md',
 'results/joint_source_census_20261101/REPRODUCE.md',
 'results/joint_source_census_20261101/INPUT_ALLOWLIST.json',
 'results/joint_source_census_20261101/EXTRACTION.json',
 'results/joint_source_filter_20261101/REPRODUCE.md',
 'results/joint_source_filter_20261101/INPUT_ALLOWLIST.json',
 'results/joint_source_filter_20261101/EXTRACTION.json',
 'results/map_free_source_audit_20261101/REPRODUCE.md',
 'results/map_free_source_audit_20261101/INPUT_ALLOWLIST.json',
 'results/map_free_source_audit_20261101/DONOR_PROOF.md',
 'results/map_free_source_audit_20261101/observer793.py',
 'results/marathon42_20261031/source781.cjs',
 'results/key_selected_return_20261031/boot754.py',
 'results/joint_source_census_20261101/watch798.cpp',
]
pins=[digest(ROOT/p) for p in files]
# Pin the historical definition bytes to inherited manifests wherever supplied.
inherited={}
for p in ('joint_source_census_20261101','joint_source_filter_20261101','map_free_source_audit_20261101'):
    for f in read(ROOT/'results'/p/'INPUT_ALLOWLIST.json')['files']:
        inherited[f['path']]=f['sha256']
for p in pins:
    if p['path'] in inherited:
        assert p['sha256']==inherited[p['path']]
save(D/'INPUT_ALLOWLIST.json',dict(files=pins,excluded=['all scratch','all raw Eye/key/answer files',
 'historical source populations','all natural books','799/800 science'],
 discovery_only=['notes/IDEAS.md','data/research-map.json'],
 missing_optional_paths=['results/joint_source_filter_20261101/controlvalidate796.py',
 'results/joint_source_filter_20261101/controls796.py']))
save(D/'OBSERVER_SEAL.json',dict(observer=digest(D/'observer801.py'),
 theorem=digest(D/'THEOREM_FREEZE.md'), pre_exposure_shell_seal=(D/'OBSERVER_SEAL.sha256').read_text(),
 scope='distinct bodies; largest=0 if no nontrivial class; historical convention=max(1,largest)',
 exposure='observer793 read only after shell seal; no historical observer imported'))
checkpoint('stage1_definitions_after')
