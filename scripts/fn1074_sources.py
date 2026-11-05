"""Fresh reserved prose windows and synthetic-only framing, no copy overlay."""
from fn1074_model import *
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
 p.write_text(normal);prior=read(G/'freshness_1074_inventory.json')['hashes'];assert sha(p)not in prior and sha(rawp)not in prior,'REUSED_SOURCE_HASH'
 return dict(book=book,status='PASS',language='English',title=title[1].strip()if title else None,url=url,characters=len(normal),normalized=pin(p),raw=pin(rawp))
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
