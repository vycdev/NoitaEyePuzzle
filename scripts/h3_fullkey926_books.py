"""One-time public provisioning; the future resume program has no network calls."""
from h3_fullkey926_common import *
import urllib.request
PILOT_BOOKS=[161,1342]
GATE_BOOKS=[46,145,55,280]
MACHINE_BOOK=829
EXCLUDED=[11,84,98,2701,345,174,768,1661,219,74,120,76,5186,7000]
def provision(ids):
 records=read(R/'BOOKS.json') if (R/'BOOKS.json').exists() else {}
 for bid in ids:
  assert bid not in EXCLUDED
  raw=O/f'pg{bid}.txt'
  if not raw.exists():
   url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';data=urllib.request.urlopen(url,timeout=90).read();raw.write_bytes(data)
  else:url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
  text=raw.read_text(encoding='utf-8-sig');start=re.search(r'\*\*\* START OF .*?\*\*\*',text);end=re.search(r'\*\*\* END OF .*?\*\*\*',text);assert start and end
  text=' '.join(re.sub('[^a-z]+',' ',text[start.end():end.start()].lower()).split());(O/f'text{bid}.txt').write_text(text);np.save(O/f'seq{bid}.npy',sequence(text,27))
  records[str(bid)]=dict(book=bid,url=url,raw_sha256=sha(raw),normalized_sha256=sha(O/f'text{bid}.txt'),characters=len(text),sequence_sha256=sha(O/f'seq{bid}.npy'))
  write(R/'BOOKS.json',records)
 return records
if __name__=='__main__':
 checkpoint('public_pilot_books_before');provision(PILOT_BOOKS);checkpoint('public_pilot_books_complete')
