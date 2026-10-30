import datetime, hashlib, json, os, pathlib, subprocess, shutil
root=pathlib.Path(__file__).resolve().parents[2]; out=pathlib.Path(__file__).resolve().parent
clock=lambda: datetime.datetime.now(datetime.timezone.utc).isoformat()
def digest(b): return hashlib.sha256(b).hexdigest()
auth=json.loads((root/'results/r63_held_out_card_20261030/AUTHENTICATION.json').read_text())
checks=[]
for x in auth['code']:
 p=x['path']; b=(root/p).read_bytes(); ref=subprocess.check_output(['git','show',auth['commit']+':'+p],cwd=root)
 checks.append(dict(path=p,bytes=len(b),sha256=digest(b),manifest_match=(len(b)==x['bytes'] and digest(b)==x['sha256']),commit_match=b==ref))
public=json.loads((root/'results/action_strength_dose_v2_20261030/AUTHENTICATION_PUBLIC_FIXTURE.json').read_text())['files']
books=[]
for x in public[:9]:
 src=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle')/x['destination']; b=src.read_bytes()
 ok=(len(b)==x['bytes'] and digest(b)==x['sha256']); dst=out/'generated/public'/pathlib.Path(x['destination']).relative_to('results/action_strength_dose_v2_20261030/generated/public');dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(b)
 books.append(dict(read_path=str(src),owned_copy=str(dst.relative_to(root)),bytes=len(b),sha256=digest(b),manifest_match=ok))
result=dict(utc=clock(),commit=auth['commit'],closure=checks,books=books,pass_=all(x['manifest_match'] and x['commit_match'] for x in checks) and all(x['manifest_match'] for x in books))
(out/'AUTHENTICATION.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
print('closure',len(checks),'books',len(books),'pass',result['pass_'])
