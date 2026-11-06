"""Verify fresh books against foreign administrative blobs, excluding own metadata."""
from fs1124_stage0 import *
def main():
 clock('freshness_foreign_confirmation_before');inv=read(G/'freshness_inventory.json');books=read(R/'PILOT_SOURCES1124.json')['books'];ids={35414,49621,47634,75017};hashes=set();seen=set();observed=0;own=0
 def walk(x,key=''):
  if isinstance(x,dict):
   for k,v in x.items():walk(v,k.lower())
  elif isinstance(x,list):
   if any(v in key for v in ['book','used_ids','reserved_ids','source_ids','reserved_or_used','reserved_gate','candidate_ids','retired_used']):ids.update(int(v) for v in x if isinstance(v,(str,int)) and str(v).isdigit())
   for v in x:walk(v,key)
  elif isinstance(x,int) and key in ['book','bid','book_id','gutenberg_id','pg_id','pg','ebook_id','text_id']:ids.add(x)
  elif isinstance(x,str):
   ids.update(map(int,re.findall(r'(?:/ebooks/|/epub/|\bPG|\bpg|A27_|A30_)(\d{3,6})',x)));hashes.update(re.findall(r'\b[0-9a-f]{64}\b',x))
 groups={}
 for row in inv['files']:
  path=row['path'];assert allowed(path),'FAIL_CLOSED_ALLOWLIST_BEFORE_CONTENT'
  if path.startswith('results/freestep2_1124_20261106/'):
   own+=1;continue
  if row['sha256'] in seen:continue
  seen.add(row['sha256']);groups.setdefault(row['lane'],[]).append(row)
 for lane,rows in groups.items():
  root=ROOT.with_name('NoitaEyePuzzle' if lane==1 else f'NoitaEyePuzzle-lane{lane}');assert all(allowed(r['path']) for r in rows)
  data=subprocess.check_output(['git','cat-file','--batch'],cwd=root,input=''.join(r['head']+':'+r['path']+'\n' for r in rows).encode());pos=0
  for row in rows:
   end=data.index(b'\n',pos);header=data[pos:end];pos=end+1;assert not header.endswith(b' missing');size=int(header.split()[-1]);blob=data[pos:pos+size];pos+=size+1;assert hashlib.sha256(blob).hexdigest()==row['sha256'];walk(json.loads(blob));observed+=1
 verdicts=[]
 for b in books:
  collisions={b['raw']['sha256'],b['normalized']['sha256'],b['collapsed_sha256'],b['normalized_newline_sha256']}&hashes
  verdicts.append(dict(book=b['book'],id_absent=b['book'] not in ids,hash_collisions=sorted(collisions)));assert b['book'] not in ids and not collisions
 write(R/'FRESHNESS_CONFIRMATION1124.json',dict(status='PASS',foreign_unique_blobs=observed,own_rows_excluded=own,books=verdicts,rule='Reparse the exact audited historical blobs after dropping only this step own administrative paths. Do not subtract own IDvalues from foreign metadata. This confirms the originally chosen books without any source/seed redraw. The original pre-content allowlist was enforced and protected/missing descriptors remain excluded/conditional.'))
 clock('freshness_foreign_confirmation_complete');checkpoint('verify fresh book IDs and hashes against foreign metadata alone')
if __name__=='__main__':main()
