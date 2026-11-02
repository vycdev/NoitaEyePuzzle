from finnish918 import *
import urllib.request
checkpoint('stage4_before',design_sha256=sha(R/'DESIGN_V31.md'));t=time.monotonic();assert (R/'REQUEST_RECEIPT.json').exists()
rows=[]
for bid,title in [(13663,'Papin rouva'),(10863,'Juha')]:
 p=G/f'pg{bid}.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
 if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=45).read())
 raw=p.read_text(encoding='utf-8-sig');assert re.search(r'^Language: Finnish',raw,re.M)
 start=re.search(r'\*\*\* START OF .*?\*\*\*',raw);end=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert start and end
 txt=' '.join(''.join(c if c in alphabet(30) else ' ' for c in raw[start.end():end.start()].lower()).split());assert len(txt)>8000
 (G/f'text{bid}.txt').write_text(txt);np.save(G/f'seq{bid}.npy',sequence(txt,30));rows.append(dict(book=bid,title=title,url=url,raw_sha256=sha(p),normalized_sha256=sha(G/f'text{bid}.txt'),characters=len(txt)))
write(R/'BOOKS_A30_V31.json',dict(rows=rows,preselected_before_calibration=True,forbidden_sets={k:v for k,v in SETS[30].items()},H=HBOOKS));charge('stage4_sources',time.monotonic()-t);checkpoint('stage4_sources_complete',books=HBOOKS,design_sha256=sha(R/'DESIGN_V31.md'))
