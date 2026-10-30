import hashlib,json,pathlib,datetime
root=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2')
base=root/'results/content_clocked_batch_20261030'
def item(p):
 b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
manifest=json.loads((base/'INPUTS.json').read_text())
checks=[]
for row in manifest['code']:
 entry=row.get('adapted',row.get('copy'))
 if not entry:continue
 p=root/entry['path']
 if not p.exists():checks.append({'path':str(p),'status':'missing'});continue
 x=item(p);x['status']='PASS' if x['sha256']==entry['sha256'] and x['bytes']==entry['bytes'] else 'MISMATCH';checks.append(x)
for row in manifest['books']:
 entry=row['copy'];p=root/entry['path'];x=item(p) if p.exists() else {'path':str(p)};x['status']='PASS' if x.get('sha256')==entry['sha256'] and x.get('bytes')==entry['bytes'] else 'MISSING_OR_MISMATCH';checks.append(x)
adapt=json.loads((base/'ADAPTATION_RECEIPTS.json').read_text())
final=adapt['adapters'][1]['final_freeze']
for x in checks:
 if x['path'].endswith('/worker701.cjs') and x['sha256']==final['sha256'] and x['bytes']==final['bytes']:
  x['status']='PASS_FINAL_ADAPTER';x['initial_input_hash_mismatch_explained_by']='ADAPTATION_RECEIPTS.json final_freeze'
files=['ARMS.json','THEORY.md','INPUTS.json','PROTOCOL.json','machines701.cjs','second701.cjs','reference701.cjs','worker701.cjs','analysis701.py','detector661.cjs']
out={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'pinned_checks':checks,'requested_files':[item(base/f) for f in files],'status':'PASS' if all(x['status'] in ('PASS','PASS_FINAL_ADAPTER') for x in checks) else 'FAIL'}
pathlib.Path('results/content_clock_dose_v2_20261030/AUTHENTICATION.json').write_text(json.dumps(out,indent=2)+'\n')
print(out['status'],len(checks),sum(x['status'] not in ('PASS','PASS_FINAL_ADAPTER') for x in checks))
