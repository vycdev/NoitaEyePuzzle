"""Last pass over explicit compact paths and ignored W505 bulk."""
from screen import R,G,S,ROOT,digest,pin,read,verify,write,utc

shared='freeze.json inputs.json main_seal.json tapes_seal.json evaluation.json'.split()
screened='deferred.json grades.json prefix.json probe_seal.json protocol.md readings.json summary.json'.split()
primary='''deferred_freeze.sha256 deferred_protocol.md deferred_tiny.json maps_freeze.sha256
maps_protocol.md maps_tiny.json native_build.json prefix_freeze.sha256 prefix_protocol.md
prefix_tiny.json toys.json map_seal.json'''.split()
files=[R/f for f in shared+screened+primary]
files.extend(R/'switch'/f for f in shared+screened+['bases.json'])
files.extend(R/'holdout'/f for f in shared+['map_seal.json'])
files.extend(R/f for f in ('filter_freeze.json','filter_protocol.md','filter_tiny.json',
                           'filter_tiny_replay.json','filter.json','filter_seal.json'))
files.extend(R/'holdout'/f for f in ('filter.json','filter_seal.json'))
files.extend(R/'late'/f for f in ('freeze.json','protocol.md','probe_seal.json','first_seal.json',
                                   'main_seal.json','grades.json'))
for stem in ('prefix','deferred','maps'):
    for line in (R/f'{stem}_freeze.sha256').read_text().splitlines():
        sha,path=line.split()
        ref=R/'deferred_protocol.md' if path=='notes/work/WORK_W505.md' else ROOT/path
        assert pin(ref)['sha256']==sha
for folder in [R,R/'switch']:
    readings=read(folder/'readings.json')
    assert all(digest(v)==k and sum(map(len,v))==1027 for k,v in readings.items())
    details=read(folder/'summary.json')['details']
    for group in details.values():
        for variant in group.values():
            assert 'reading' not in variant['euler']
            if 'reading' in variant['plant']:
                assert sum(h.startswith(variant['plant']['reading']) for h in readings)==1
# summary.py's missing query field on switch variants defaults to zero.
switch_queries={p.name:len((p/'queries.jsonl').read_text().splitlines()) for p in (G/'switch/tapes').iterdir()}
bulk=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and p.name!='inventory.json']
write(G/'inventory.json',bulk)
write(R/'receipt.json',dict(utc=utc(),bulk=pin(G/'inventory.json'),bulk_files=len(bulk),
    bulk_bytes=sum(p['bytes'] for p in bulk),switch_query_counts=switch_queries,
    scripts=[pin(p) for p in sorted(S.rglob('*.py'))],results=[pin(p) for p in files]))
sizes=[f.stat().st_size for f in files+[R/'receipt.json']]
assert max(sizes)<1<<20 and sum(sizes)<5<<20
print(len(sizes),max(sizes),sum(sizes))
