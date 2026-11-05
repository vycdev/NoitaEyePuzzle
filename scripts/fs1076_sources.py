from fs1076_model import *
ALPH=ABC;COPIES=[]
def target_lcp(i,j):return fork(i,j)
defs(ROOT/'scripts/m81_1054_model.py',{'plant'},globals())
def makeplant(model,key,book,seed):
 plain,source=plant(book,model,key,seed);ct,collisions=encode(model,key,plain,True);assert physical(model,key,plain)==ct and collisions==0
 nc=dict(i=0,s=54,j=1,u=57,n=34,unequal=sum(a!=b for a,b in zip(plain[0][54:88],plain[1][57:91])));assert nc['unequal']>0;source['deliberately_noncopied_passage']=nc;source['copy_overlay']=[]
 facts=structural(ct);facts['pass']=facts['lengths']and facts['forks']==36 and facts['mask49']and facts['doubles']==0 and facts['labels']==83 and facts['pearson']<=180 and facts['max_count']<=35 and source['mask_source_status']=='PASS'
 return plain,ct,source,facts
def fetch():
 clock('source_preflight_before');res=read(R/'RESERVATIONS1076.json');prior=read(G/'freshness_1076_inventory.json');rows=[]
 for e in res['books']:
  b=e['book'];p=G/f'books/A27_{b}.txt';rawp=G/f'books/PG{b}.raw.txt';url=f'https://www.gutenberg.org/cache/epub/{b}/pg{b}.txt'
  try:
   if not rawp.exists():rawp.write_bytes(urllib.request.urlopen(url,timeout=25).read())
   raw=rawp.read_text(encoding='utf-8-sig');lang=re.search(r'^Language:\s*(.+)$',raw,re.M);title=re.search(r'^Title:\s*(.+)$',raw,re.M);title=title[1].strip()if title else e['title']
   row=dict(book=b,title=title,url=url,status='PENDING_TITLE_REVIEW')
   if not lang or lang[1].strip()!='English':row['status']='REJECT_LANGUAGE'
   elif re.search(r'\b(poems?|poetry|verse|fables|plays?|dictionary|songs|nonsense|phrasebook|index|indices|sonnets?|hymns?|dramatic|tragedy|comedy|ballads?|tales and poems)\b',title,re.I):row['status']='REJECT_TITLE'
   else:
    start=re.search(r'\*\*\* START OF .*?\*\*\*',raw);end=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert start and end,'MARKERS'
    normal=''.join(c for c in unicodedata.normalize('NFKD',raw[start.end():end.start()].lower())if not unicodedata.combining(c));normal=' '.join(re.sub('[^a-z]+',' ',normal).split());assert len(normal)>=20000,'SHORT'
    p.write_text(normal);assert sha(p)not in prior['hashes']and sha(rawp)not in prior['hashes'],'REUSED_SOURCE_HASH'
    row.update(characters=len(normal),raw=pin(rawp),normalized=pin(p))
  except Exception as ex:row=dict(book=b,title=e['title'],status='FETCH_OR_PREFLIGHT_FAILED',error=repr(ex))
  rows.append(row);write(R/'SOURCES1076.json',dict(rows=rows,used_ids=[],before_plants=True));print('SOURCE',b,row['status'],row['title'],flush=True)
  if sum(r['status']=='PENDING_TITLE_REVIEW'for r in rows)>=88:break
 clock('source_downloads_complete',candidates=len(rows))
if __name__=='__main__':fetch()
