"""Pinned 1040 natural-fork definitions with task-local source storage."""
from sa1060_common import *
import urllib.request,unicodedata

def normalize(s,a):return re.sub(r'\s+',' ',''.join(c for c in unicodedata.normalize('NFC',s.lower())if c in ABC[a]or c.isspace())).strip()
def definitions():
 tree=ast.parse((ROOT/'scripts/gp1040_plants.py').read_text());names={'pool','groups','branches','triple_options','choose_text'};ns=dict(globals());exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name in names],type_ignores=[]),'pinned1040_source_definitions','exec'),ns);return ns

def fetch(bid):
 p=G/f'books/pg{bid}.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
 if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=25).read())
 raw=p.read_text(encoding='utf-8-sig');assert re.search(r'(?m)^Language:\s*English',raw)
 lo=re.search(r'\*\*\* START OF .*?\*\*\*',raw);hi=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert lo and hi
 body=raw[lo.end():hi.start()];norm=normalize(body,27);assert len(norm)>20000
 np=G/f'books/A27_{bid}.txt';np.write_text(norm);segments=[]
 for off in [0]+[m.end()for m in re.finditer(r'[.!?;:,](?:["”’\x27)\]]*)\s+|\n\s*\n',body)]:
  s=normalize(body[off:off+1800],27)
  if len(s)>=160:segments.append(dict(offset=off,text=s[:400]))
 sp=G/f'books/segments_{bid}.json';write(sp,segments)
 return dict(book=bid,A=27,url=url,title=re.search(r'(?m)^Title:\s*(.*)',raw)[1],raw=pin(p),normalized=pin(np),segments=pin(sp),raw_sha256=sha(p),normalized_sha256=sha(np),collapsed_sha256=hashlib.sha256(norm.replace(' ','').encode()).hexdigest())

def prepare():
 clock('sources_before');res=read(R/'RESERVATIONS1060.json');inv=read(G/'freshness_INITIAL.json');books=[];reject=[]
 for bid in res['reserved_ids']:
  try:
   b=fetch(bid);assert not({b['raw_sha256'],b['normalized_sha256'],b['collapsed_sha256']}&set(inv['hashes']))
  except(OSError,UnicodeError,AssertionError)as e:reject.append(dict(book=bid,reason=str(e)));continue
  books.append(b);print('source',bid,b['title'],flush=True)
  if len(books)==8:break
 assert len(books)==8
 res.update(status='SOURCE_POOLS_SELECTED_NO_PLANTS',books=books,source_rejects=reject,pool_roles=dict(sanity=[b['book']for b in books[:4]],target_and_R48=[b['book']for b in books[:4]],gate=[b['book']for b in books[4:]]),selection='first8 passing language length hash checks in published reservation order; no source draw or solver result used',quality_clause_starts=[len(definitions()['pool'](books[i:i+4],27))for i in [0,4]])
 write(R/'RESERVATIONS1060.json',res);clock('sources_complete',books=len(books))
if __name__=='__main__':prepare()
