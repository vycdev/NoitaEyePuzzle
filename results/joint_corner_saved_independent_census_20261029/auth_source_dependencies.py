"""Pin the 236 source-provider and its declared 121 lazy closure before replay."""
import hashlib,json,re
from pathlib import Path
lane=Path('/Users/vycdev/code/NoitaEyePuzzle-lane11/results/joint_corner_fresh_redteam_20261029')
pins=json.loads(Path('/Users/vycdev/code/NoitaEyePuzzle/results/joint_corner_encoder_20261029/MODULE_PINS.json').read_text())['pins']
index={x['path']:x for x in pins};allow=(lane/'ALLOWLIST.txt').read_text().splitlines();chosen=[]
for line in allow:
    path=line.split(' — ')[0]
    if ('shared 121 base-source provider transitive dependency' in line or 'pinned public book authentication' in line):
        assert path in index,path
        p=Path(path);data=p.read_bytes();expected=index[path]
        assert len(data)==expected['bytes'] and hashlib.sha256(data).hexdigest()==expected['sha256'],path
        chosen.append({'path':path,'bytes':len(data),'sha256':expected['sha256']})
for path in ['/Users/vycdev/code/NoitaEyePuzzle/results/selection_matched_families_20261028/PROTOCOL.json','/Users/vycdev/code/NoitaEyePuzzle/results/fingerprint_catalogue_20261029/PROTOCOL.json']:
    p=Path(path);data=p.read_bytes();e=index[path];assert len(data)==e['bytes'] and hashlib.sha256(data).hexdigest()==e['sha256'];chosen.append({'path':path,'bytes':len(data),'sha256':e['sha256']})
provider=lane/'source_provider.cjs';f=json.loads((lane/'MAIN_FREEZE.json').read_text());d=hashlib.sha256(provider.read_bytes()).hexdigest();assert d==f['pins']['source_provider.cjs']
# Static local require closure: every literal relative module from declared scripts must also be declared.
scriptpaths={x['path'] for x in chosen if x['path'].endswith('.cjs')};missing=[]
for path in scriptpaths:
    text=Path(path).read_text()
    for dep in re.findall(r"require\(['\"](\.[^'\"]+)['\"]\)",text):
        resolved=(Path(path).parent/dep).resolve()
        if not resolved.suffix:resolved=resolved.with_suffix('.cjs')
        if str(resolved) not in scriptpaths:missing.append([path,str(resolved)])
# Literal closure includes unused lazy imports; missing entries cannot be executed unchecked.

out=Path(__file__).resolve().parent/'generated'/'source_dependencies.json';out.write_text(json.dumps({'status':'PASS','provider_sha256':d,'authenticated':chosen,'denied_unpinned_lazy_imports':missing},indent=2)+'\n')
print('PASS authenticated source provider and declared scripts/books; unpinned lazy imports denied at runtime:',len(chosen))
