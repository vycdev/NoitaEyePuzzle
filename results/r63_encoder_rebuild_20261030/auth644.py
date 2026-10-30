import hashlib,json,pathlib,subprocess
root=pathlib.Path(__file__).resolve().parents[2]; other=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle'); own=pathlib.Path(__file__).resolve().parent
commit='5e91fa8cabc01f75d7663f74c1d3e5b2ae0286f9'
paths=subprocess.check_output(['git','ls-tree','-r','--name-only',commit,'results/r63_held_out_card_20261030'],cwd=root,text=True).splitlines()
paths=[p for p in paths if p.endswith(('.cjs','.py'))]
rows=[]
for p in paths:
 b=(other/p).read_bytes();ref=subprocess.check_output(['git','show',f'{commit}:{p}'],cwd=root)
 rows.append({'path':str(other/p),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b),'commit_match':b==ref})
books=json.loads((own/'AUTHENTICATION.json').read_text())['books']
for b in books:
 p=other/'results/r63_held_out_card_20261030/generated/public'/pathlib.Path(b['owned_copy']).relative_to('results/r63_encoder_rebuild_20261030/generated/public');raw=p.read_bytes();b['actual_factory_read_path']=str(p);b['actual_match']=hashlib.sha256(raw).hexdigest()==b['sha256'] and len(raw)==b['bytes']
report={'commit':commit,'code':rows,'books':books,'pass':all(r['commit_match'] for r in rows) and all(b['actual_match'] for b in books)}
(own/'AUTHENTICATION_644.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print('644 scripts',len(rows),'books',len(books),'pass',report['pass'])
