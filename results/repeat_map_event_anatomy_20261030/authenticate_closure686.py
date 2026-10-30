import pathlib,json,hashlib,time,datetime,subprocess
B=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle');D=pathlib.Path(__file__).resolve().parent;t=time.monotonic();out=[]
pin='results/r63_held_out_card_20261030/AUTHENTICATION.json';assert (B/pin).read_bytes()==subprocess.check_output(['git','show','5e91fa8c:'+pin])
for path,fields in [('results/repeat_map_delay_tension_20261030/AUTHENTICATION.json',('files','saved644')),('results/r63_held_out_card_20261030/AUTHENTICATION.json',('code','generated'))]:
 manifest=json.loads((B/path).read_text())
 for field in fields:
  for e in manifest[field]:
   p=B/e['path'];rec={'manifest':str(B/path),'category':field,'path':str(p),'expected_bytes':e['bytes'],'expected_sha256':e['sha256']}
   if not p.is_file():rec['status']='MISSING'
   else:
    h=hashlib.sha256()
    with p.open('rb') as f:
     for block in iter(lambda:f.read(1048576),b''):h.update(block)
    rec['bytes']=p.stat().st_size;rec['sha256']=h.hexdigest();rec['status']='PASS' if rec['bytes']==e['bytes'] and rec['sha256']==e['sha256'] else 'MISMATCH'
   out.append(rec)
result={'files':out,'counts':{s:sum(x['status']==s for x in out) for s in ('PASS','MISSING','MISMATCH')},'seconds':time.monotonic()-t,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(D/'CLOSURE_AUTHENTICATION.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(result['counts'],result['seconds'])

p=D/'INPUTS.json';v=json.loads(p.read_text());v['inherited_closure_allowlist']=[{'path':x['path'],'bytes':x['expected_bytes'],'sha256':x['expected_sha256']} for x in out];v['inherited_closure_receipt']='CLOSURE_AUTHENTICATION.json';p.write_text(json.dumps(v,indent=2,sort_keys=True)+'\n')
