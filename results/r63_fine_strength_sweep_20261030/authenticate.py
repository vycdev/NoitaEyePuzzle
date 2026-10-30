import pathlib, json, hashlib, subprocess, shutil, datetime
R=pathlib.Path(__file__).resolve().parents[2]; D=pathlib.Path(__file__).resolve().parent; G=D/'generated'; O='results/action_strength_dose_v2_20261030'; src=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle')
def sha(b): return hashlib.sha256(b).hexdigest()
def git(*args): return subprocess.check_output(['git',*args],cwd=R)
head=git('rev-parse','HEAD').decode().strip(); receipt=json.loads((R/O/'AUTHENTICATION_621.json').read_text()); names=[]
for x in receipt['files']:
 p=pathlib.Path(x['destination']); names.append(str(p))
# The 632 generator and study implementation are 621-derived, including its explicit edits.
for n in ['worker621.cjs','study621.py','PROTOCOL.json','THEORY.md','controls621.cjs','controls621.py','reused611/common599.py','reused611/audit611.py','reused611/second599.py','AUTHENTICATION_621.json','AUTHENTICATION_PUBLIC_FIXTURE.json','DIFF_AGAINST_621.patch']:
 names.append(O+'/'+n)
entries=[]
for name in sorted(set(names)):
 b=git('show',head+':'+name); assert (R/name).read_bytes()==b, name
 dest=G/'closure'/pathlib.Path(name).relative_to(O);dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b)
 entries.append({'path':name,'sha256':sha(b),'bytes':len(b),'commit_matches':True})
inputs=json.loads((R/O/'AUTHENTICATION_PUBLIC_FIXTURE.json').read_text())['files']; books=[]
for q in inputs:
 p=src/q['destination']; b=p.read_bytes();assert len(b)==q['bytes'] and sha(b)==q['sha256'],str(p)
 rel=q['destination'].split('/generated/',1)[1];dest=G/'closure/generated'/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b)
 books.append({'source':str(p),'destination':str(dest.relative_to(R)),'sha256':sha(b),'bytes':len(b)})
for x in ('tmp','cache'): (G/'closure/generated'/x).mkdir(exist_ok=True)
(D/'AUTHENTICATION.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'head':head,'inherited_621_commit':receipt['commit'],'files':entries,'inputs':books,'status':'PASS'},indent=2)+'\n')
print('authenticated',len(entries),'tracked dependencies and',len(books),'public inputs')
