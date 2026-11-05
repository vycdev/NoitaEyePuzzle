from fs1076_model import *
ALPH=ABC;COPIES=[]
# Prospective human title review of the reserved catalogue: prose novels,
# histories, memoirs, essays and natural-history narratives; omit all uncertain
# mixed collections, plays, poetry, phrasebooks, indices and reference lists.
APPROVED={22408,26734,25780,45723,21415,5803,26667,46332,61477,4712,752,28801,25355,37957,19488,12849,60968,21562,22849,20888,22547,418,56665,45580,34967,57393,77104,6944,21243,30433,1438,26517,5434,57641,79783,4737,25482,22200,27950,42401,68152,6173,9274,71796,55905,21635,12916,2664,50115,21824,20218,4693,67180,506,6340,11323,53038,26345,1606,18450,21003,495,318,22270,79773,21633,27439,65974,25356,27650,7144,21177,1154,18190,30576,79812,11984,8545,20276,41562,19678,41771,22169,26324,3251,20928,67090,27866,9057,46661,21608,28294,7885,6842,7477,18961,9914,22334,26086,25977,22439,71127,70109,18787}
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
  if e['book']not in APPROVED:continue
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
  if sum(r['status']=='PENDING_TITLE_REVIEW'for r in rows)>=78:break
 clock('source_downloads_complete',candidates=len(rows))
if __name__=='__main__':fetch()
