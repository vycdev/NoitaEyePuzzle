import anatomy672 as a,json,hashlib,time,collections,pathlib
from pilot672 import rows

def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def run():
 a.stamp('audit_start');t=time.monotonic();root=a.D.parents[1];auth=json.loads((root/'results/r63_held_out_card_20261030/AUTHENTICATION.json').read_text());failed=[];checked=0
 for x in auth['code']:
  p=root/x['path']
  if not p.exists() or p.stat().st_size!=x['bytes'] or sha(p)!=x['sha256']:failed.append(x['path'])
  checked+=1
 copied=0;orig=root/'results/r63_held_out_card_20261030/reused611';replica=a.G/'reused611'
 for p in orig.rglob('*'):
  if p.is_file():
   q=replica/p.relative_to(orig);assert q.is_file() and sha(p)==sha(q);copied+=1
 assert sha(root/'results/r63_held_out_card_20261030/worker621.cjs')==sha(a.G/'worker621.cjs')
 length=[98,102,117,101,136,123,118,119,113];n=0;keys=0;source_by_trial={};books=collections.Counter()
 for p in rows(a.SRC/'packets.jsonl'):
  assert [len(s) for s in p['S']]==length
  if not p['control']:
   h=hashlib.sha256(json.dumps(p['key'],separators=(',',':'),ensure_ascii=False).encode()).hexdigest();assert h==p['key_hash'];keys+=1
   assert [len(s) for s in p['pt']]==length
  books[p['book']['id'],p['language']]+=1;n+=1
 assert n==16384 and keys==12288
 out={'status':'PASS' if not failed else 'DISCREPANCY','authenticated_632_code_entries_checked':checked,'failed_code_entries':failed,'owned_closure_files_byte_identical':copied,'original_key_hashes_checked':keys,'body_order':['E1','W1','E2','W2','E3','W3','E4','W4','E5'],'body_lengths':length,'books':[{ 'id':k[0],'language':k[1],'carriers':v} for k,v in sorted(books.items())],'seconds':time.monotonic()-t};a.save(a.D/'IDENTITIES.json',out);a.stamp('audit_end',status=out['status']);print(json.dumps(out));assert not failed
if __name__=='__main__':run()
