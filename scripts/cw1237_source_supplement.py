"""Before-plant replacement of short source pools that lack any natural C12 join."""
from cw1237_stage0 import *
def main():
 setup();clock('stage0_source_suitability_supplement');au=read(G/'reservation_audit.json');nums=set(au['numeric_IDs']);titles=set(au['normalized_titles']);old=read(R/'SOURCES1237.json');books=[b for b in old['books']if b['language']=='EN'];attempts=[]
 candidates=[x['title']for x in read(G/'books/FI_index.json')['query']['allpages']]
 preferred=['Laki sotatuomioistuimista ja oikeudenkäynnistä niissä','Laki vapaaehtoisesta maanpuolustuksesta','Laki sotatilasta','Laki oppivelvollisuudesta','Laki kunnallisen jaoituksen muuttamisesta','Laki valtion viroista ja toimista suoritettavan palkkauksen perusteista']
 candidates=preferred+[x for x in candidates if x not in preferred]
 ss=set(au['exact_strings'])
 for title in candidates:
  if len(books)==8:break
  bid='WS:fi:'+title.replace(' ','_');url='https://fi.wikisource.org/wiki/'+quote(title.replace(' ','_'))
  if bid in ss or url in ss or norm(title)in titles or any(b['book']==bid for b in old['books']):continue
  assert clock('stage0_FI_supplement')<895,'STAGE0_15MIN'
  try:
   raw=get(url);stem=f'longFI{len(books)-4}';rp=G/f'books/{stem}.html';rp.write_bytes(raw);text=raw.decode();pg={int(v)for v in re.findall(r'gutenberg\.org/(?:ebooks/|files/|cache/epub/)(\d+)',text)};assert not pg&nums
   pp=ParagraphText();pp.feed(text);body=html.unescape(''.join(pp.out));cnt=collections.Counter(re.findall('[a-zåäö]+',body.lower()));assert len(body)>12000 and cnt['ja']>=10 and cnt['ja']>4*(cnt['och']+1);bp=G/f'books/{stem}.body.txt';bp.write_text(body);books.append(dict(book=bid,title=title,language='FI',url=url,raw=pin(rp),body=pin(bp),language_counts={k:cnt[k]for k in('ja','on','että','och')}));print('FI',title,len(body),flush=True)
  except Exception as e:attempts.append(dict(title=title,error=repr(e)))
 assert len(books)==8
 for lang in('EN','FI'):
  for i,b in enumerate(x for x in books if x['language']==lang):b['half']='SWAP'if i<2 else'M1_6_FALLBACK'
 dump('PRELIMINARY_SOURCES1237',old)
 dump('SOURCES1237',dict(utc=utc(),books=books,attempts=attempts,source_boundaries='Gutenberg blank-line paragraphs and sentence punctuation, never hard-wrapped lines.',supersedes_before_plants='Short FI law pools admitted zero complete natural C12 joins; no plant, key draw or decoder call used those pools. Their reservations remain consumed.'))
 res=read(R/'RESERVATIONS1237.json');res['preliminary_unused_sources']=res['sources'];res['sources']=books;res['amended_utc']=utc();res['no_plants']=True;dump('RESERVATIONS1237',res)
 dump('SOURCE_SUPPLEMENT1237',dict(utc=utc(),reason='The4shortFItextsarevalidsourcesbutyield0naturalC12joins. Replacebeforeanyplantwith4freshlongFinnishlawtexts, preservingtheirconsumedreservations.',preliminary=pin(R/'PRELIMINARY_SOURCES1237.json'),sources=pin(R/'SOURCES1237.json'),selection_without_solver=True))
 checkpoint('stage0 beforeplant fresh longFI source suitability supplement')
if __name__=='__main__':main()
