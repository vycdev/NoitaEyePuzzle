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
def full_review():
 clock('full_subtitle_review_before');initial=R/'SOURCES_INITIAL1080.json';assert not initial.exists();shutil.copyfile(R/'SOURCES1080.json',initial);shutil.copyfile(R/'SOURCE_AUDIT1080.json',R/'SOURCE_AUDIT_INITIAL1080.json');src=read(R/'SOURCES1080.json');rows=[]
 for r in src['rows']:
  if r.get('language')=='Finnish'or r['status']=='PASS_PROSE_REVIEW':
   raw=(ROOT/r.get('raw',dict(path=f'generated/bf1080/books/PG{r["book"]}.raw.txt'))['path']).read_text(encoding='utf-8-sig');title=re.search(r'^Title:.*?(?=\n\n)',raw,re.M|re.S);full=title[0]if title else r.get('title','');r['full_title']=full
   reject=bool(re.search(r'\b(poems?|poetry|verse|plays?|näytelmä|huvinäytelmä|kertomarunoja|runoja)\b',full,re.I))
   if r['status']=='PASS_PROSE_REVIEW'and reject:r['status']='REJECT_FULL_SUBTITLE_MIXED_VERSE'
   rows.append(dict(book=r['book'],full_title=full,language=r['language'],prose_subtitle_reject=reject))
 books=[r['book']for r in src['rows']if r['status']=='PASS_PROSE_REVIEW'];assert len(books)>=32;src['allocation']={p:{m:books[base+4*i:base+4*i+4]for i,m in enumerate(MODELS)}for p,base in [('pilot',0),('gate',16)]};src['review']='Complete publictitle/subtitlereviewbeforeanynewplant;76071mixedverse/proseexcluded;fresh32bookallocationrecomputedwithoutanyplantoutcome.';write(R/'SOURCES1080.json',src)
 write(R/'TITLE_REVIEW1080.json',dict(status='PASS_BEFORE_ANY_NEW_PLANT',initial=pin(initial),initial_audit=pin(R/'SOURCE_AUDIT_INITIAL1080.json'),reviewed=rows,English_rejected=[76071],Finnish_prospective_gate_rejected=[76053,76106],Finnish_gate_replacements=[76037,76068,76081,76099],new_English_allocation=src['allocation'],plants_generated=0,answers_graded=0));clock('full_subtitle_review_complete',approved_English=len(books))
if __name__=='__main__':fetch()if sys.argv[1]=='fetch'else full_review()if sys.argv[1]=='full_review'else approve(sys.argv[2:])
