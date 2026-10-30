#!/Users/vycdev/eyeloop/venv/bin/python
"""Read-only authentication of the named 632 closure; no research results read."""
import hashlib, json, pathlib, subprocess
root = pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle')
prefix = pathlib.Path('results/action_strength_dose_v2_20261030')
a = json.loads((root/prefix/'AUTHENTICATION_621.json').read_text())
p = json.loads((root/prefix/'AUTHENTICATION_PUBLIC_FIXTURE.json').read_text())
rows=[]
for f in a['files']:
    path=f['destination']; local=root/path
    # 632 adapted some files; the committed 632 version is the correct reference.
    proc=subprocess.run(['git','show',f'50a3a0b0:{path}'],cwd=root,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
    if proc.returncode:
        rows.append({'path':path,'status':'NOT_IN_632_COMMIT'}); continue
    b=local.read_bytes() if local.is_file() else b''
    rows.append({'path':path,'status':'PASS' if b==proc.stdout else 'MISMATCH_OR_MISSING','sha256':hashlib.sha256(b).hexdigest()})
for f in p['files']:
    path=f['destination']; local=root/path
    if not local.is_file(): rows.append({'path':path,'status':'MISSING'}); continue
    b=local.read_bytes(); rows.append({'path':path,'status':'PASS' if len(b)==f['bytes'] and hashlib.sha256(b).hexdigest()==f['sha256'] else 'MISMATCH','sha256':hashlib.sha256(b).hexdigest()})
for name in ['THEORY.md','PROTOCOL.json','REPRODUCE.md','AUTHENTICATION_PUBLIC_FIXTURE.json','REPLAY.json']:
    path=str(prefix/name); b=(root/path).read_bytes(); proc=subprocess.run(['git','show',f'50a3a0b0:{path}'],cwd=root,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
    # REPLAY is delivery output; use delivery commit if absent from research commit.
    ref='50a3a0b0'
    if proc.returncode: ref='de963cb0'; proc=subprocess.run(['git','show',f'{ref}:{path}'],cwd=root,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
    rows.append({'path':path,'ref':ref,'status':'PASS' if proc.returncode==0 and b==proc.stdout else 'MISMATCH_OR_MISSING','sha256':hashlib.sha256(b).hexdigest()})
out={'source_root':str(root),'research_commit':'50a3a0b0','delivery_commit':'de963cb0','allowlist':'Only paths enumerated here plus named step-632 report and ledger entries','items':rows}
out['status']='PASS' if all(x['status']=='PASS' for x in rows) else 'FAIL'
print(json.dumps(out,indent=2))
