"""Public-book materialization; no source or model selection from solver outcomes."""
from rt1023_common import *
import urllib.request,xml.etree.ElementTree as E,unicodedata,re
checkpoint('reservation_refresh')
inv=read(GEN/'reservation_inventory.json');books=[]
for a,book in [(27,56310),(27,56311),(30,77934),(30,78759)]:
    assert book not in inv['ids'],('SOURCE_COLLISION',book)
    meta=urllib.request.urlopen(f'https://www.gutenberg.org/ebooks/{book}.rdf',timeout=30).read();r=E.fromstring(meta)
    langs=[z.text for z in r.findall('.//{http://purl.org/dc/terms/}language//{http://www.w3.org/1999/02/22-rdf-syntax-ns#}value')]
    assert ('en' if a==27 else 'fi') in langs
    raw=urllib.request.urlopen(f'https://www.gutenberg.org/cache/epub/{book}/pg{book}.txt',timeout=30).read()
    (GEN/f'books/pg{book}.txt').write_bytes(raw)
    text=raw.decode('utf-8-sig');start=re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*?\*\*\*',text,re.I);end=re.search(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK',text,re.I)
    text=text[start.end() if start else 0:end.start() if end else len(text)]
    alphabet='abcdefghijklmnopqrstuvwxyz'+('äöå' if a==30 else '')+' '
    text=''.join(c for c in unicodedata.normalize('NFC',text.lower()) if c in alphabet);collapsed=' '.join(text.split())
    (GEN/f'books/A{a}_{book}.txt').write_text(text)
    hashes=[hashlib.sha256(v).hexdigest() for v in [raw,text.encode(),collapsed.encode()]]
    assert all(h not in inv['hashes'] for h in hashes)
    books.append({'A':a,'book':book,'title':r.find('.//{http://purl.org/dc/terms/}title').text,'languages':langs,'url':f'https://www.gutenberg.org/cache/epub/{book}/pg{book}.txt','characters':len(text),'raw_sha256':hashes[0],'normalized_sha256':hashes[1],'collapsed_sha256':hashes[2]})
write(OUT/'RESERVATIONS1023.json',{'status':'PASS','manifests':len(inv['files']),'explicit_fields':len(inv['explicit_used_fields']),'used_ids':sorted(inv['ids']),'new_books':books,'all_ids_and_three_hashes_disjoint':True,'inventory':pin(GEN/'reservation_inventory.json')})
checkpoint('reservation_materialized',books=4)
