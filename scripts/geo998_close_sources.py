from geo998_fresh_actual import *
def main():
 clock('source_close_before');ids,hs,rows,policy=actual_inventory();selected=[]
 for f,keys in [('FRESHNESS998.json',['gate_books']),('FRESHNESS_A30_998.json',['all_reserved'])]:
  x=read(R/f)
  for k in keys:selected +=[dict(branch=f,**v)for v in x[k]]
 bad=[dict(book=x['book'],branch=x['branch'])for x in selected if x['book']in ids or x['normalized_sha256']in hs or x['collapsed_sha256']in hs]
 write(G/'source_close_inventory998.json',rows);write(R/'FRESHNESS_CLOSE998.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),collision_books=bad,credited=not bad,source_lists=len(rows),source_inventory_sha256=sha(G/'source_close_inventory998.json'),policy=policy,selected=[dict(book=x['book'],branch=x['branch'],normalized_sha256=x['normalized_sha256'],collapsed_sha256=x['collapsed_sha256'])for x in selected]));clock('source_close_checkpoint',collision_books=bad)
 assert not bad,'Freshness collision removesgatecredit; no post-answer replacement'
if __name__=='__main__':main()
