"""Prospective source-only correction before any deferred pilot is generated."""
from fn1074_sources import *
BAD=['prometheus bound','king henry v','the amores','taming of the shrew','yule-log glow','idioms and proverbs','polyglot of foreign proverbs','continental monthly','on shipboard','the iliad','index of the project gutenberg']
def allowed(row):return row['status']=='PASS'and not any(q in row.get('title','').lower()for q in BAD)
def main():
 clock('deferred_prose_review_before');p=R/'DEFERRED_SOURCES1074.json';old=read(p);oldpin=pin(p);write(R/'DEFERRED_SOURCES_REVIEW1_1074.json',old);rows=old['rows'];prior=read(G/'freshness_1074_deferred_inventory.json')['hashes'];usedhash=set();good=[]
 for r in rows:
  if not allowed(r):continue
  assert r['normalized']['sha256']not in prior and r['raw']['sha256']not in prior
  assert r['normalized']['sha256']not in usedhash;usedhash.update([r['normalized']['sha256'],r['raw']['sha256']]);good.append(r['book'])
 attempted={r['book']for r in rows}
 for book in read(R/'DEFERRED_RESERVATIONS1074.json')['reserved_ids']:
  if len(good)>=64:break
  if book in attempted:continue
  try:r=fetch(book)
  except Exception as e:r=dict(book=book,status='FETCH_FAILED',error=repr(e))
  rows.append(r);print('EXTRA_SOURCE',book,r['status'],r.get('title'),flush=True)
  if allowed(r):
   assert r['normalized']['sha256']not in prior and r['raw']['sha256']not in prior and r['normalized']['sha256']not in usedhash;usedhash.update([r['normalized']['sha256'],r['raw']['sha256']]);good.append(book)
 assert len(good)>=64,len(good)
 models=['BITRANK','BEATTY','RUNFLIP','TWOHOLE','ODDSKIP','GRAYCLOCK','WALSHSTEP','CARRY13'];alloc={m:dict(pilot=good[8*j:8*j+4],gate=good[8*j+4:8*j+8])for j,m in enumerate(models)}
 write(p,dict(rows=rows,allocation=alloc,used_ids=[],before_plants=True,source_only_correction='Explicit title review removes plays,verse,phrasebooks and ambiguous mixed collections before any deferred scientific plant;no outcome-based source selection.',excluded=[dict(book=r['book'],title=r.get('title'))for r in rows if r['status']=='PASS'and not allowed(r)]))
 write(R/'DEFERRED_SOURCE_CORRECTION2_1074.json',dict(initial=pin(R/'DEFERRED_SOURCES_REVIEW1_1074.json'),original_pin=oldpin,final=pin(p),before_any_deferred_plants=True,excluded=read(p)['excluded'],models_and_seeds_unchanged=True))
 clock('deferred_prose_review_complete',books=len(good));checkpoint('prospective source title correction before deferred plants')
if __name__=='__main__':main()
