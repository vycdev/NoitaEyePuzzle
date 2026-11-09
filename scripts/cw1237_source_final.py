"""Preplant natural-boundary source suitability completion, no puzzle fitting."""
from cw1237_stage0 import *
from urllib.parse import unquote,urlparse

def main():
 setup();au=read(G/'reservation_audit.json');ss=set(au['exact_strings']);titles=set(au['normalized_titles']);nums=set(au['numeric_IDs']);old=read(R/'SOURCES1237.json');out=[b for b in old['books']if b['language']=='EN'or(b['language']=='FI'and b['half']=='SWAP')];new=[next(b for b in old['books']if b['language']=='FI'and b['half']=='M1_6_FALLBACK'and 'vapaaehtoisesta'in b['title'])];attempts=[]
 for title in ['Rikoslaki','Suomen perustuslaki','Suomen Hallitusmuoto','Merilaki','Kauppakaari','Asevelvollisuuslaki','Kunnallislaki maalaiskunnille','Kunnallislaki kaupungeille','Painovapauslaki']:
  if len(new)==2:break
  assert clock('stage0_source_final')<895
  if 'WS:fi:'+title.replace(' ','_')in ss or norm(title)in titles:continue
  try:
   url='https://fi.wikisource.org/wiki/'+quote(title.replace(' ','_'));raw=get(url);text=raw.decode();canonical=re.search(r'<link rel="canonical" href="([^"]+)"',text);canonical=html.unescape(canonical[1])if canonical else url;canonical_title=unquote(canonical.split('/wiki/')[-1]).replace('_',' ');bid='WS:fi:'+canonical_title.replace(' ','_');assert bid not in ss and norm(canonical_title)not in titles
   pg={int(v)for v in re.findall(r'gutenberg\.org/(?:ebooks/|files/|cache/epub/)(\d+)',text)};assert not pg&nums;pp=ParagraphText();pp.feed(text);body=html.unescape(''.join(pp.out));cnt=collections.Counter(re.findall('[a-zåäö]+',body.lower()));assert len(body)>25000 and cnt['ja']>20 and cnt['ja']>4*(cnt['och']+1)
   stem=f'finalFI{len(new)}';rp=G/f'books/{stem}.html';bp=G/f'books/{stem}.body.txt';rp.write_bytes(raw);bp.write_text(body);new.append(dict(book=bid,title=canonical_title,language='FI',url=canonical,raw=pin(rp),body=pin(bp),half='M1_6_FALLBACK',language_counts={k:cnt[k]for k in('ja','on','että','och')}));print('FI',title,len(body),flush=True)
  except Exception as e:attempts.append(dict(title=title,error=repr(e)));print('skip',title,repr(e),flush=True)
 assert len(new)==2
 dump('SOURCE_SUITABILITY_HISTORY1237',old);old['books']=out+new;old['final_attempts']=attempts;old['source_pair_assignment']='Preplant suitability only: each disjoint half has2EN2FI sources capable of whole natural C12 joins; abandoned reservations stay consumed.';dump('SOURCES1237',old);res=read(R/'RESERVATIONS1237.json');res.setdefault('superseded_unused_sources',[]).extend([b for b in res['sources']if b['language']=='FI'and b['half']=='M1_6_FALLBACK']);res['sources']=old['books'];res['amended_utc']=utc();dump('RESERVATIONS1237',res)
 checkpoint('stage0 final beforeplant source boundaries and reservations')
if __name__=='__main__':main()
