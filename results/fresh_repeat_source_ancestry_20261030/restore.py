import hashlib,json,pathlib
source=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/forced_repeat_eye_vs_natural_v2_20261030')
target=pathlib.Path(__file__).resolve().parent/'generated/closure'
for entry in json.loads((source/'BULK_MANIFEST.json').read_text())['files']:
 name=entry['path']
 if not name.startswith('generated/mirror/'):continue
 data=(source/name).read_bytes()
 if len(data)!=entry['bytes'] or hashlib.sha256(data).hexdigest()!=entry['sha256']:raise ValueError(name)
 dst=target/name.removeprefix('generated/mirror/');dst.parent.mkdir(parents=True,exist_ok=True)
 if dst.exists() and dst.read_bytes()!=data:raise ValueError('changed closure '+name)
 if not dst.exists():dst.write_bytes(data)
print('authenticated closure restored')
