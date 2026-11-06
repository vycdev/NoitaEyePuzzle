"""Hash-only source freshness check of the exact Stage0administrative allowlist."""
from rc1140_common import *
def main():
 clock('stage4_fresh_hash_audit_before');inv=read(G/'reservation_inventory.json');heads={r['lane']:r['head'] for r in inv['heads']};grouped=collections.defaultdict(list)
 for r in inv['rows']:grouped[r['lane']].append(r['path'])
 hashes=set();blobs=set();paths=0
 def walk(x):
  if isinstance(x,dict):
   for v in x.values():walk(v)
  elif isinstance(x,list):
   for v in x:walk(v)
  elif isinstance(x,str) and re.fullmatch('[0-9a-f]{64}',x):hashes.add(x)
 for lane,ps in grouped.items():
  root=ROOT.with_name('NoitaEyePuzzle' if lane==1 else f'NoitaEyePuzzle-lane{lane}');raw=subprocess.check_output(['git','cat-file','--batch'],cwd=root,input=''.join(heads[lane]+':'+p+'\n' for p in ps).encode());at=0
  for p in ps:
   end=raw.index(b'\n',at);hdr=raw[at:end];at=end+1
   if hdr.endswith(b' missing'):continue
   size=int(hdr.split()[-1]);data=raw[at:at+size];at+=size+1;digest=hashlib.sha256(data).hexdigest();paths+=1
   if digest not in blobs:
    blobs.add(digest)
    try:walk(json.loads(data))
    except ValueError:pass
 sources=read(R/'SOURCES1140.json')['books'];checks=[]
 for b in sources:
  hit=[kind for kind in ['raw','normalized'] if b[kind]['sha256'] in hashes];assert not hit,(b['book'],hit);checks.append(dict(book=b['book'],raw_and_normalized_no_prior_metadata_hash_match=True))
 write(R/'FRESH_HASH_AUDIT1140.json',dict(status='PASS',checks=checks,administrative_paths=paths,unique_blobs=len(blobs),prior_declared_hashes=len(hashes),no_other_source_content_read=True,scope='Exact Stage0metadata paths and frozen per-lane commits only. Distinct from accessible prior IDs and declared raw/normalized content hashes; protected/missing metadata remains unassured.'))
 clock('stage4_fresh_hash_audit_complete',books=len(checks))
if __name__=='__main__':main()
