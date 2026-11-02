from study907 import *
clock('GENRE_CATALOG_BEFORE');t=time.monotonic();docs=documents();out={}
for genre in GENRES:
 for lang in ['en','fi']:
  out[genre+'|'+lang]={name:dict(documents=GENRES[genre][h::2],sets=len(pool(docs,genre,lang,h)))for h,name in enumerate(['calibration','confirmation'])}
save('CATALOG.json',out);charge('catalog',t);clock('STAGE1_CHECKPOINT',cells=len(out),menu_sha256=sha(P/'GENRES.md'))
print(canonical(out))
