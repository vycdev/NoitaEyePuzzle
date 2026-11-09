"""Public text retrieval, with exact reserved-ID and language checks."""
from cb1236_stage0 import norm
from cb1236_common import *
import html, unicodedata, urllib.request
from urllib.parse import quote,unquote
from html.parser import HTMLParser
defs(ROOT/'scripts/tk1229_source_fix.py',{'Text'},globals())

def finnish(title,au,stem,short=False):
    bid='WS:fi:'+title.replace(' ','_');url='https://fi.wikisource.org/wiki/'+quote(title.replace(' ','_'))
    assert bid not in set(au['exact_strings']) and url not in set(au['exact_strings']) and norm(title)not in set(au['normalized_titles']),'RESERVED'
    rp=G/f'books/{stem}.html'
    if not rp.exists():rp.write_bytes(urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 (Noita puzzle public corpus)'}),timeout=20).read())
    s=rp.read_text();assert '<html'in s and 'lang="fi"'in s
    pg={int(v)for v in re.findall(r'gutenberg\.org/(?:ebooks/|files/|cache/epub/)(\d+)',s)};assert not pg&set(au['numeric_IDs']),'RESERVED_CROSS_REFERENCE'
    parser=Text();parser.feed(s);text=html.unescape(''.join(parser.out));tok=collections.Counter(re.findall('[a-zåäö]+',text.lower()));counts={k:tok[k]for k in('ja','että','on','och','att','the','and')}
    assert (len(text)>500 and counts['ja']>=2 and counts['ja']>3*counts['och']) if short else (len(text)>2500 and counts['ja']>=5 and counts['että']>=1 and counts['ja']>4*(counts['och']+1)),'SHORT_OR_NOT_FINNISH_TEXT'
    bp=G/f'books/{stem}.body.txt';bp.write_text(text)
    return dict(book=bid,title=title,language='FI',url=url,raw=pin(rp),body=pin(bp),language_counts=counts,metadata_language='fi',gutenberg_cross_references=sorted(pg))

FI_CANDIDATES=['Ilmailu Suomessa','Kaksi Kirjoitus-laatua','Kaunis-kirjallisuuden tilaisuus Suomessa','K. A. Gottlund ja hänen suomenkieliset sanomalehtensä','Kristinopin ydin unhotettu','Miksi ranskalaiset eivät anna arvoa saksalaiselle kirjallisuudelle','Mikä on naisasian lopullinen ohjelma?','Laki mooseksenuskolaisista','Laki kadonneen henkilön julistamisesta kuolleeksi','Keisarillisen Majesteetin Armollinen Julistus toimenpiteistä Suomen tilattoman väestön taloudellisen ja yhteiskunnallisen aseman parantamiseksi','Asetus sisältävä erinäisiä puolueettomuutta koskevia määräyksiä','Armollinen Asetus juhlamenojenohjeista Suomen valtiopäiviä avattaessa ja päätettäessä','Kertomus maalaisoloista']
