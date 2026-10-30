import hashlib,json,pathlib,shutil
source=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/forced_repeat_eye_vs_natural_v2_20261030'); target=pathlib.Path(__file__).resolve().parent/'generated/closure'; manifest=json.loads((source/'BULK_MANIFEST.json').read_text());count=0
for entry in manifest['files']:
 name=entry['path']
 if not name.startswith('generated/mirror/'):continue
 data=(source/name).read_bytes()
 if len(data)!=entry['bytes'] or hashlib.sha256(data).hexdigest()!=entry['sha256']:raise ValueError(name)
 out=target/name.removeprefix('generated/mirror/');out.parent.mkdir(parents=True,exist_ok=True)
 if out.exists() and out.read_bytes()!=data:raise ValueError('destination changed '+str(out))
 if not out.exists():out.write_bytes(data)
 count+=1
print('authenticated closure files',count)
