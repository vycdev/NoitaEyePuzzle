"""Preplant Finnish military-law source supplement for the second half."""
from cw1237_stage0 import *
def main():
 setup();clock('stage0_last_source');assert clock('stage0_last_source_clock')<895
 au=read(G/'reservation_audit.json');title='Maalaiskuntain kunnallislaki 1917';bid='WS:fi:'+title.replace(' ','_');assert bid not in au['exact_strings']and norm(title)not in au['normalized_titles'];url='https://fi.wikisource.org/wiki/'+quote(title.replace(' ','_'));raw=get(url);text=raw.decode();pp=ParagraphText();pp.feed(text);body=html.unescape(''.join(pp.out));assert len(body)>30000;rp=G/'books/militaryFI.html';bp=G/'books/militaryFI.body.txt';rp.write_bytes(raw);bp.write_text(body);book=dict(book=bid,title=title,language='FI',half='M1_6_FALLBACK',url=url,raw=pin(rp),body=pin(bp))
 old=read(R/'SOURCES1237.json');dump('SOURCE_PAIR_HISTORY1237',old);books=[b for b in old['books']if not(b['language']=='FI'and'vapaaehtoisesta'in b['title'])]+[book];old['books']=books;dump('SOURCES1237',old);res=read(R/'RESERVATIONS1237.json');res.setdefault('superseded_unused_sources',[]).extend([b for b in res['sources']if b not in books]);res['sources']=books;res['amended_utc']=utc();dump('RESERVATIONS1237',res);print('FI',title,len(body),flush=True)
 checkpoint('stage0 final natural-source supplement beforeplants')
if __name__=='__main__':main()
