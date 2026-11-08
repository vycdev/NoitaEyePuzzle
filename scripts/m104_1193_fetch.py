from m104_1193_common import *
import urllib.request,unicodedata
clock('fetch_before')
out=[]
for x in read(R/'RESERVATIONS1193.json')['books']:
 bid=x['book'];p=G/f'books/PG{bid}.raw.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
 if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=40).read())
 raw=p.read_text(encoding='utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',raw);z=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert a and z
 header=raw[:a.start()];lang=re.search(r'^Language:\s*(.+)',header,re.M);title=re.search(r'^Title:\s*(.+)',header,re.M)
 print(bid,lang[1],title[1],flush=True);assert ('English'if x['language']=='EN'else'Finnish')in lang[1]
 bp=G/f'books/PG{bid}.body.txt';bp.write_text(raw[a.end():z.start()]);out.append(x|dict(title=title[1],url=url,raw=pin(p),body=pin(bp)))
write(R/'SOURCES1193.json',dict(books=out,source_law='1186 segmented word-boundary source with literal shared tree/mask/copied spans; not nine unedited continuous passages.',freshness_scope=read(R/'RESERVATIONS1193.json')['freshness_scope']))
