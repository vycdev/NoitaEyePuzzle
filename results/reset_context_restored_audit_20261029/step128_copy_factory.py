import pathlib,json,re,hashlib,shutil
src=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2'); dest=pathlib.Path(__file__).parent/'generated'/'factory'; protocol=json.loads((src/'results/b_s2_source_sweep_20261029/PROTOCOL.json').read_text()); pins={x['path']:x for x in protocol['pins']}; todo=['scripts/s2_robust_null_20261029.cjs','scripts/marathon8b_detector_20261029.cjs']; seen=set()
while todo:
 rel=todo.pop()
 if rel in seen: continue
 seen.add(rel); f=src/rel; pin=pins.get(rel)
 if not pin or hashlib.sha256(f.read_bytes()).hexdigest()!=pin['sha256']: raise RuntimeError('unverified dependency '+rel)
 target=dest/rel; target.parent.mkdir(parents=True,exist_ok=True); shutil.copyfile(f,target)
 for m in re.findall(r"require\(['\"](\./[^'\"]+\.cjs)['\"]\)",f.read_text()): todo.append(str(pathlib.Path(rel).parent/m))
rel='results/fingerprint_catalogue_20261029/PROTOCOL.json'; f=src/rel; pin=pins[rel]
assert hashlib.sha256(f.read_bytes()).hexdigest()==pin['sha256']; target=dest/rel; target.parent.mkdir(parents=True,exist_ok=True); shutil.copyfile(f,target)
print('Copied',len(seen),'verified scripts and one protocol')
rel='results/selection_matched_families_20261028/PROTOCOL.json'; f=src/rel; freeze=json.loads((src/'results/selection_matched_families_20261028/FREEZE.json').read_text()); assert hashlib.sha256(f.read_bytes()).hexdigest()==freeze['protocol_sha256']; target=dest/rel; target.parent.mkdir(parents=True,exist_ok=True); shutil.copyfile(f,target)
