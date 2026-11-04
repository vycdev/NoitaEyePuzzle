from geo998_sources import *
from geo998_fresh_actual import actual_inventory
def main():
 clock('A30_source_before');ids,hs,rows,policy=actual_inventory();write(R/'SOURCE_AUDIT_POLICY998.json',policy);write(G/'A30_source_inventory998.json',rows)
 html=urllib.request.urlopen('https://www.gutenberg.org/browse/languages/fi',timeout=30).read().decode()
 bids=list(dict.fromkeys(map(int,re.findall(r'href="/ebooks/(\d+)"',html))))
 chosen=[];rejected=[]
 for bid in bids:
  if bid in ids:continue
  try:
   x=getbook(bid,'Finnish','A30');assert x['normalized_sha256']not in hs and x['collapsed_sha256']not in hs
   chosen.append(x);print('A30reserved',bid,x['title'],flush=True)
  except Exception as exc:rejected.append(dict(book=bid,reason=str(exc)))
  if len(chosen)==6:break
 assert len(chosen)==6
 write(R/'FRESHNESS_A30_998.json',dict(pilot_books=chosen[:2],gate_books=chosen[2:],all_reserved=chosen,source_metadata_files=[dict(path=r['path'],sha256=r['sha256'])for r in rows],source_inventory_sha256=sha(G/'A30_source_inventory998.json'),rejected=rejected,rule='Finnish-only books disjoint byIDs and normalized/collapsed hashes from958-997committed source union and inherited977reservations. Pilot and gate books disjoint. Six reserved before generation.'))
 clock('A30_source_checkpoint',books=[x['book']for x in chosen])
if __name__=='__main__':main()
