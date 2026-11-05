"""Public prose candidate review and the unchanged1076 natural-window builder."""
from bf1080_common import *
ALPH=ABC;COPIES=[]
def target_lcp(i,j):return fork(i,j)
defs(ROOT/'scripts/m81_1054_model.py',{'plant'},globals())
defs(ROOT/'scripts/fs1076_sources.py',{'makeplant'},globals())
def fetch():
 clock('source_fetch_before');res=read(R/'RESERVATIONS1080.json');prior=read(G/'freshness_1080_inventory.json');rows=[]
 if(R/'SOURCES1080.json').exists():rows=read(R/'SOURCES1080.json')['rows']
 done={r['book']for r in rows}
 for e in res['books']:
  if e['book']in done:continue
  b=e['book'];p=G/f'books/A27_{b}.txt';rawp=G/f'books/PG{b}.raw.txt';url=f'https://www.gutenberg.org/cache/epub/{b}/pg{b}.txt';row=dict(book=b,url=url,status='FETCH_PENDING')
  try:
   if not rawp.exists():rawp.write_bytes(urllib.request.urlopen(url,timeout=20).read())
   raw=rawp.read_text(encoding='utf-8-sig');lang=re.search(r'^Language:\s*(.+)$',raw,re.M);title=re.search(r'^Title:\s*(.+)$',raw,re.M);row.update(title=title[1].strip()if title else'UNKNOWN',language=lang[1].strip()if lang else'UNKNOWN')
   if not lang or lang[1].strip()!='English':row['status']='REJECT_LANGUAGE'
   elif re.search(r'\b(poems?|poetry|verse|fables|plays?|dictionary|songs|nonsense|phrasebook|index|indices|sonnets?|hymns?|dramatic|tragedy|comedy|ballads?|tales and poems|magazine|periodical|handbook|manual|bibliography|catalogue|journal|constitution)\b',row['title'],re.I):row['status']='REJECT_PROSE_TITLE'
   else:
    start=re.search(r'\*\*\* START OF .*?\*\*\*',raw);end=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert start and end,'PUBLIC_BOUNDARIES'
    normal=''.join(c for c in unicodedata.normalize('NFKD',raw[start.end():end.start()].lower())if not unicodedata.combining(c));normal=' '.join(re.sub('[^a-z]+',' ',normal).split());assert len(normal)>=25000,'SHORT_PROSE'
    p.write_text(normal);assert not{sha(p),sha(rawp)}&set(prior['hashes']),'PRIOR_SOURCE_HASH'
    row.update(status='PENDING_PROSE_REVIEW',characters=len(normal),raw=pin(rawp),normalized=pin(p))
  except Exception as ex:row.update(status='FETCH_OR_PREFLIGHT_FAILED',error=repr(ex))
  rows.append(row);write(R/'SOURCES1080.json',dict(rows=rows,used_ids=[],before_plants=True));print('SOURCE',b,row['status'],row.get('title'),flush=True)
  if sum(r['status']in ['PENDING_PROSE_REVIEW','PASS_PROSE_REVIEW']for r in rows)>=60:break
 clock('source_fetch_complete',rows=len(rows))
def approve(ids):
 src=read(R/'SOURCES1080.json');selected=set(map(int,ids))
 for r in src['rows']:
  if r['book']in selected:assert r['status']=='PENDING_PROSE_REVIEW';r['status']='PASS_PROSE_REVIEW'
 books=[r['book']for r in src['rows']if r['status']=='PASS_PROSE_REVIEW'];assert len(books)>=32,len(books)
 src['review']='Prospective English prose title review, no generated plants or search outcomes.'
 src['allocation']={p:{m:books[base+4*i:base+4*i+4]for i,m in enumerate(MODELS)}for p,base in [('pilot',0),('gate',16)]};write(R/'SOURCES1080.json',src)
 clock('source_prose_review_complete',books=books);checkpoint('public English prose review and disjoint cohort allocation')
if __name__=='__main__':fetch()if sys.argv[1]=='fetch'else approve(sys.argv[2:])
