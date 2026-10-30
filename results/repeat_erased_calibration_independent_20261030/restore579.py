import pathlib,json,hashlib,shutil
P=pathlib.Path(__file__).resolve().parent;root=P.parents[1];spec=json.loads((P/'SPEC.json').read_text());prefix='results/repeat_erased_total_coverage_calibration_20261030/generated/mirror/';dest=P/'generated/mirror'
for e in spec['dependencies']:
 if not e['path'].startswith(prefix):continue
 rel=e['path'][len(prefix):];choices=[root/rel,pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane13')/rel];src=next((p for p in choices if p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest()==e['sha256']),None)
 if src is None:raise FileNotFoundError(rel)
 out=dest/rel;out.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,out)
w=dest/'results/repeat_erased_total_coverage_calibration_20261030/worker489.cjs';(w.parent/'worker579.cjs').write_text(w.read_text().replace('489000000,...tags','579000000,...tags'))
print('PASS pinned mirror restoration')
