"""Qualify fresh Finnish Wikisource works before the first puzzle plant."""
from tk1229_stage0 import *
from html.parser import HTMLParser
from urllib.parse import quote,unquote
class Text(HTMLParser):
    def __init__(self):super().__init__();self.depth=0;self.out=[];self.skip=0
    def handle_starttag(self,tag,attrs):
        d=dict(attrs)
        if tag=='div' and ('mw-parser-output' in d.get('class','') or self.depth):self.depth+=1
        if self.depth and tag in ('script','style'):self.skip+=1
        if self.depth and tag in ('p','br','li','tr','h1','h2','h3'):self.out.append('\n')
    def handle_endtag(self,tag):
        if self.depth and tag in ('script','style'):self.skip=max(0,self.skip-1)
        if tag=='div' and self.depth:self.depth-=1
    def handle_data(self,s):
        if self.depth and not self.skip:self.out.append(s)
def main():
    clock('source_fix',True);a=read(G/'reservation_audit.json');reserved=set(a['strings']);titles=set(a['titles']);nums=set(a['numeric_union'])
    candidates=['Kertomus Hämeenkyrön pitäjästä','Kertomus Maalahden pitäjästä','Kehittymisoppi ja uskonto','Olaus Petrin tuomarinohjeet','Autoasetus','Kansallisen kirjallisuuden arvo','Juhani Aho ja hänen uusin teoksensa','Kommunistisen puolueen manifesti suomeksi','Kuvaelmia kansan elämästä Salmin kihlakunnassa','Kalevipoeg jumalaistarulliselta ja historialliselta kannalta katsottuna','Kasvitieteellisestä luontais-systeemista','Katsaus Suomen Valtionarkiston syntyyn, kasvuun ja nykyiseen organisaatioon (1883)','Laulu- ja soittotaidosta Liperin ja Polvijärven pitäjissä','Kertomus maalaisoloista','Asetus painovapaudesta Suomessa ja sen käyttämisen ehdoista','Armollinen Asetus juhlamenojenohjeista Suomen valtiopäiviä avattaessa ja päätettäessä','Asetus ulkomaalaisten Suomeen tulosta ja oleskelusta maassa (1926)','Ilmailu Suomessa','Laki mooseksenuskolaisista','Laki kadonneen henkilön julistamisesta kuolleeksi','Keisarillisen Majesteetin Armollinen Julistus toimenpiteistä Suomen tilattoman väestön taloudellisen ja yhteiskunnallisen aseman parantamiseksi','Asetus sisältävä erinäisiä puolueettomuutta koskevia määräyksiä','Kaksi Kirjoitus-laatua','Kaunis-kirjallisuuden tilaisuus Suomessa','K. A. Gottlund ja hänen suomenkieliset sanomalehtensä','Kristinopin ydin unhotettu','Miksi ranskalaiset eivät anna arvoa saksalaiselle kirjallisuudelle','Mikä on naisasian lopullinen ohjelma?']
    qualified=[];attempts=[]
    for i,title in enumerate(candidates):
        assert clock('Wikisource')<1450,'STAGE0_CAP'
        bid='WS:fi:'+title.replace(' ','_');url='https://fi.wikisource.org/wiki/'+quote(title.replace(' ','_'))
        if bid in reserved or url in reserved or norm(title) in titles:continue
        try:
            rp=G/f'books/WS{i}.html'
            if not rp.exists():rp.write_bytes(urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 (Noita puzzle public corpus)'}),timeout=20).read())
            s=rp.read_text(); assert '<html' in s and ('lang="fi"' in s),'NO_FINNISH_METADATA'
            pg={int(v) for v in re.findall(r'gutenberg\.org/(?:ebooks/|files/|cache/epub/)(\d+)',s)}
            assert not pg&nums,'RESERVED_GUTENBERG_CROSS_REFERENCE'
            parser=Text();parser.feed(s);text=html.unescape(' '.join(parser.out));tok=collections.Counter(re.findall('[a-zåäö]+',text.lower()));counts={k:tok[k] for k in ('ja','että','on','och','att','the','and')}
            assert len(text)>2000 and counts['ja']>=5 and counts['että']>=1 and counts['ja']>4*(counts['och']+1),'NOT_FINNISH_PROSE_OR_TOO_SHORT'
            bp=G/f'books/WS{i}.body.txt';bp.write_text(text)
            qualified.append(dict(book=bid,title=title,language='FI',url=url,raw=pin(rp),body=pin(bp),language_counts=counts,metadata_language='fi',unreserved=True,gutenberg_cross_references=sorted(pg)))
            print('qualified',bid,len(text),counts,flush=True)
            if len(qualified)>=14 and sum(x['body']['bytes']>20000 for x in qualified)>=2:break
        except Exception as e:attempts.append(dict(book=bid,error=repr(e)));print('reject',bid,repr(e),flush=True)
    large=[x for x in qualified if x['body']['bytes']>20000];selected=large[:2]
    pool=[x for x in qualified if x not in selected][:12]
    assert len(selected)==2 and len(pool)==12,(len(selected),len(pool))
    old=read(R/'SOURCES1229.json');books=[b for b in old['books'] if b['language']=='EN']+selected
    dump('SOURCES1229',dict(books=books,attempts=old['attempts']+attempts,no_plants=True))
    res=read(R/'RESERVATIONS1229.json');res.update(selected=books,qualified_FI=True,utc=utc(),source_fix='Live Finnish Wikisource works; failed Runeberg volume candidates preserved; no plant generated before this supplement.')
    dump('RESERVATIONS1229',res)
    dump('SOURCE_POOL1229',dict(utc=utc(),candidates=pool,requested=12,qualified=12,not_reserved_for_use_by_1229=True,audit=pin(G/'reservation_audit.json'),all_checked_against_committed_ID_title_and_PG_cross_reference_set=True))
    dump('SOURCE_FIX1229',dict(utc=utc(),selected=selected,pool=pool,attempts=attempts,seconds=clock('source_fix_done'),no_plants=True))
    checkpoint('stage0 Finnish Wikisource source fix and twelve-source pool')
if __name__=='__main__':main()
