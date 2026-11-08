from bp1206_common import *
from bp1206_stage0 import BOOKS
import urllib.request
rows=[]
for b,l,r in BOOKS:
 p=G/f'books/PG{b}.raw.txt';url=f'https://www.gutenberg.org/cache/epub/{b}/pg{b}.txt'
 if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=40).read())
 raw=p.read_text(encoding='utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',raw);z=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert a and z
 bp=G/f'books/PG{b}.body.txt';bp.write_text(raw[a.end():z.start()]);head=raw[:a.start()]
 rows.append(dict(book=b,language=l,role=r,title=re.search(r'^Title:\s*(.+)',head,re.M)[1],author=re.search(r'^Author:\s*(.+)',head,re.M)[1],raw=pin(p),body=pin(bp),url=url))
 print(b,l,r,rows[-1]['title'],flush=True)
dump('SOURCES1206',dict(books=rows,law='1203 segmented word-boundary suffix/copy/mask law',FI_author='Volter Kilpi',Eye_imports=0))
