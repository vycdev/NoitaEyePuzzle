import hashlib,json,pathlib
D=pathlib.Path(__file__).resolve().parent;root=D.parent.parent
f=json.loads((D/'FREEZE.json').read_text())
for p,sha in f['owned'].items():assert hashlib.sha256((D/p).read_bytes()).hexdigest()==sha,p
for p,sha in f['dependencies'].items():assert hashlib.sha256((root/p).read_bytes()).hexdigest()==sha,p
print('all frozen hashes match')
