from cwg956_common import *
from cwg956_source import fetch

def main():
 clock('sources_before');menu=read(R/'GEOMETRY_MENU.json');excluded=set();aud=[]
 paths=['results/marathon63_20261103/SOURCES.json','results/m63_rest_955_20261103/SOURCES_REST.json','results/m63_rest_955_20261103/SOURCES_GX.json']
 def walk(v):
  if isinstance(v,dict):
   for k,x in v.items():
    if k in('book','gutenberg_id','pg')and isinstance(x,int):excluded.add(x)
    if k in('books','old_book_ids','inherited_excluded','excludes_934_943')and isinstance(x,list):excluded.update(z for z in x if isinstance(z,int))
    walk(x)
  elif isinstance(v,list):
   for x in v:walk(x)
 for p in paths:walk(read(ROOT/p));aud.append(dict(path=p,sha256=sha(ROOT/p)))
 menu['books']['hard']=[64 if x==65 else x for x in menu['books']['hard']];bids=sum(menu['books'].values(),[]);assert not excluded.intersection(bids)
 records=[]
 for bid in bids:
  clock('before_book',book=bid);record=fetch(bid);records.append(record);print(canon(record),flush=True)
 write(R/'SOURCES.json',dict(books=records,stages=menu['books'],inherited_excluded=sorted(excluded),audit=aud,source_scope='Fresh IDs against allowed inherited945-955 inventories, plus title/alias preflight. No unpublished952/954 source selection accessed; cannot certify disjointness from prohibited unpublished sources. Verbatim normalized public prose windows with artificial seams.'));clock('sources_checkpoint')
if __name__=='__main__':runstage('sources',main)
