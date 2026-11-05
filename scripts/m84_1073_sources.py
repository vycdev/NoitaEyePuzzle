"""Fresh reserved prose windows and synthetic-only framing, no copy overlay."""
from m84_1073_model import *
ALPH=ABC;COPIES=[]
def target_lcp(i,j):return fork(i,j)
# The proven source-window union/join constructor is reused, with no copied
# passage unions. Its model-specific four-character conditioning is disclosed.
defs(ROOT/'scripts/m81_1054_model.py',{'plant'},globals())
_plant=plant
def fetch(book):
 p=G/f'books/A27_{book}.txt';rawp=G/f'books/PG{book}.raw.txt'
 url=f'https://www.gutenberg.org/cache/epub/{book}/pg{book}.txt'
 if not rawp.exists():rawp.write_bytes(urllib.request.urlopen(url,timeout=35).read())
 raw=rawp.read_text(encoding='utf-8-sig');lang=re.search(r'^Language:\s*(.+)$',raw,re.M);title=re.search(r'^Title:\s*(.+)$',raw,re.M)
 if not lang or lang[1].strip()!='English':return dict(book=book,status='SOURCE_REJECTED_LANGUAGE',language=lang[1].strip()if lang else None)
 if title and re.search(r'\b(poems?|poetry|verse|fables|plays|dictionary|songs|nonsense)\b',title[1],re.I):return dict(book=book,status='SOURCE_REJECTED_NONPROSE_TITLE',title=title[1].strip())
 start=re.search(r'\*\*\* START OF .*?\*\*\*',raw);end=re.search(r'\*\*\* END OF .*?\*\*\*',raw)
 if not start or not end:return dict(book=book,status='SOURCE_REJECTED_MARKERS')
 rawtext=raw[start.end():end.start()];normal=''.join(c for c in unicodedata.normalize('NFKD',rawtext.lower())if not unicodedata.combining(c));normal=' '.join(re.sub('[^a-z]+',' ',normal).split())
 if len(normal)<15000:return dict(book=book,status='SOURCE_REJECTED_SHORT',characters=len(normal))
 p.write_text(normal);prior=read(G/'freshness_1073_inventory.json')['hashes'];assert sha(p)not in prior and sha(rawp)not in prior,'REUSED_SOURCE_HASH'
 return dict(book=book,status='PASS',language='English',title=title[1].strip()if title else None,url=url,characters=len(normal),normalized=pin(p),raw=pin(rawp))
def prepare_sources():
 clock('stage2_source_preflight_before');res=read(R/'RESERVATIONS1073.json');rows=[]
 # Reserve40, preflight prospectively; use32 for distinct pilot/gate books.
 for book in res['reserved_ids']:
  if sum(r['status']=='PASS'for r in rows)>=32:break
  try:row=fetch(book)
  except Exception as e:row=dict(book=book,status='FETCH_FAILED',error=repr(e))
  rows.append(row);print('SOURCE',book,row['status'],flush=True)
  clock('stage2_source_preflight_checkpoint',attempts=len(rows),passed=sum(r['status']=='PASS'for r in rows))
 good=[r for r in rows if r['status']=='PASS'];assert len(good)>=16,('PUBLIC_SOURCE_COUNT',len(good))
 # Eight books/model if4 retained; if fewer than32 accepted, retain2 or3.
 count=min(4,len(good)//8)
 # Exposed supplied-key controls have already used the first four allocations.
 # Keep every such book on the pilot side, never in a fresh gate.
 control_books=[25801,25804,23790,1346]
 ordered=[r for b in control_books for r in good if r['book']==b]+[r for r in good if r['book']not in control_books]
 pilot=ordered[:4*count];gate=ordered[4*count:8*count]
 alloc={m:dict(pilot=[r['book']for r in pilot[4*i:4*i+4]],gate=[r['book']for r in gate[4*i:4*i+4]])for i,m in enumerate(MODELS[:count])}
 write(R/'SOURCES1073.json',dict(rows=rows,allocation=alloc,used_ids=[],prospective=True,source_filter='English metadata, prose-title preflight, >=15000 normalized characters, public START/END markers, fresh raw/normalized hash. Exposed control books excluded from gate. No prose/key/pilot outcome selects books.'))
 clock('stage2_sources_complete',models=list(alloc),books=len(good));return alloc
def makeplant(model,key,book,seed):
 plain,source=_plant(book,model,key,seed);ct,collisions=encode(model,key,plain,True)
 assert physical(model,key,plain)==ct and collisions==0
 # An explicit shifted interval is deliberately independent, not copied.
 noncopy=dict(i=0,s=54,j=1,u=57,n=34,unequal=sum(a!=b for a,b in zip(plain[0][54:88],plain[1][57:91])))
 assert noncopy['unequal']>0,'NONCOPY_CONTROL_NOT_DISTINCT'
 source['deliberately_noncopied_passage']=noncopy;source['copy_overlay']=[]
 facts=structural(ct);facts['inverse_collisions']=collisions
 facts['pass']=facts['lengths']and facts['forks']==36 and facts['mask49']and facts['doubles']==0 and facts['labels']==83 and facts['pearson']<=180 and facts['max_count']<=35 and source['mask_source_status']=='PASS'
 return plain,ct,source,facts
if __name__=='__main__':prepare_sources()
