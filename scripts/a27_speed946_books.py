"""Exact public source provisioning and source separation frozen before pilots."""
from a27_speed946_sourcecommon import *
import urllib.request
PILOT_BOOKS=[551,552];FRESH_GATE_BOOKS=[434,903,1024,917]
EXCLUDED=[11,84,98,2701,345,174,768,1661,219,74,120,76,5186,7000,35,161,1342,46,145,55,280,829,20291,1023,2166,470,3776,2500,580,968,967,700]
def provision(bids,expected=None,record=True):
 records=read(R/'BOOKS.json')if(R/'BOOKS.json').exists()else{}
 for bid in bids:
  raw=O/f'pg{bid}.txt';textpath=O/f'text{bid}.txt'
  url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
  if not raw.exists():raw.write_bytes(urllib.request.urlopen(url,timeout=50).read())
  source=raw.read_text(encoding='utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',source);b=re.search(r'\*\*\* END OF .*?\*\*\*',source);assert a and b
  language=re.search(r'^Language:\s*(.*)',source,re.M);assert language and'English'in language[1]
  text=normalize(source[a.end():b.start()],27);textpath.write_text(text);np.save(O/f'seq{bid}.npy',sequence(text,27))
  rec=dict(book=bid,title=re.search(r'^Title:\s*(.*)',source,re.M)[1],url=url,raw_sha256=sha(raw),normalized_sha256=sha(textpath),sequence_sha256=sha(O/f'seq{bid}.npy'),characters=len(text))
  if expected and str(bid)in expected:
   ex=expected[str(bid)];assert rec['normalized_sha256']==ex.get('normalized_sha256',ex.get('text_sha256')),('BOOK_CHANGED',bid,rec)
  records[str(bid)]=rec
  if record:write(R/'BOOKS.json',records)
 return records

def fresh():
 assert not set(PILOT_BOOKS+FRESH_GATE_BOOKS)&set(EXCLUDED)
 write(R/'SOURCE_FREEZE.json',dict(pilot=PILOT_BOOKS,gate=FRESH_GATE_BOOKS,excluded=EXCLUDED,shared_gate_books_across_five_rules=True,all_book_choices_before_case_generation=True,framing='941 R2 OPENINGS_ONLY_WORD_WINDOWS; no MAPW/18-block condition',score_screen=False))
 provision(PILOT_BOOKS+FRESH_GATE_BOOKS)
if __name__=='__main__':stage('stage0_fresh_source_provision',fresh)
