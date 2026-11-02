from finnish_gate925_common import *
import urllib.request
POOL=[13593,13580,12612,13663,10863,10481,11940,11967,60049,48387]
HBOOKS=[10927,13850,13919]
def run():
 checkpoint('stage1_design_and_sources_before',design_sha256=sha(R/'DESIGN_V32.md'));t=time.monotonic()
 write(R/'DESIGN_V32_FREEZE.json',dict(sha256=sha(R/'DESIGN_V32.md'),utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),new_books_scored=False))
 excluded=set(read(R/'PINS.json')['excluded_finnish_books']);assert not set(HBOOKS)&(excluded|set(POOL));rows=[]
 for bid in POOL+HBOOKS:
  p=O/f'pg{bid}.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
  if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=45).read())
  raw=p.read_text(encoding='utf-8-sig');assert re.search(r'^Language: Finnish',raw,re.M),(bid,'not Finnish')
  start=re.search(r'\*\*\* START OF .*?\*\*\*',raw);end=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert start and end
  txt=' '.join(''.join(c if c in alphabet(30) else ' ' for c in raw[start.end():end.start()].lower()).split());assert len(txt)>8000
  target=O/f'text{bid}.txt'
  if target.exists():assert target.read_text()==txt
  else:target.write_text(txt)
  np.save(O/f'seq{bid}.npy',sequence(txt,30))
  title=re.search(r'^Title:\s*(.*)',raw,re.M)[1].strip();rows.append(dict(book=bid,title=title,role='C' if bid in POOL else 'H',url=url,raw_sha256=sha(p),normalized_sha256=sha(target),characters=len(txt)))
  print(bid,title,len(txt),flush=True)
 write(R/'BOOKS_V32.json',dict(T_unchanged=SETS[30]['T'],pool=POOL,H=HBOOKS,excluded_finnish_books=sorted(excluded),rows=rows));checkpoint('stage1_sources_complete',books=len(rows),seconds=time.monotonic()-t)
if __name__=='__main__':run()
