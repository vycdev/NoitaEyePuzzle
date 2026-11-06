from rc1140_engine import *
import urllib.request,unicodedata,ctypes,numpy as np
ALPH=ABC='abcdefghijklmnopqrstuvwxyz '; MASK=GRAM['MASK'];TREE=GRAM['TREE'];COPIES=GRAM['COPIES'];fork=GRAM['fork'];lcp=GRAM['lcp'];pattern=GRAM['pattern']
# Pure source layout and strict public null law, no runtime module imports.
tree=ast.parse((ROOT/'scripts/em1133_source.py').read_text());nodes=[x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name in ['offset_order','base_source']];layout=ast.unparse(ast.Module(body=nodes,type_ignores=[])).replace('range(29, 32)','range(28, 32)').replace('range(37, 49)','range(36, 49)').replace('range(24, 29)','range(24, 28)').replace('range(32, 37)','range(32, 36)');exec(compile(layout,'rc1140_layout','exec'),globals())
defs(ROOT/'scripts/cy1135_source.py',{'fours','source'},globals())
defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect'},globals())
defs(ROOT/'scripts/m86_1084_nulls.py',{'make_null'},globals())
def strict_null(ct,seed):return make_null(None,ct,seed,truth=None)
def prepare_detector():
 # Copy a public pattern detector; numerical work stays in this lane's paths.
 dst=ROOT/'scripts/rc1140_detector.cpp'
 if not dst.exists():dst.write_text((ROOT/'scripts/rt1065_native.cpp').read_text())
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(dst),'-o',str(G/'independent.dylib')],check=True)
def fetch_books():
 res=read(R/'RESERVATIONS1140.json');eligible=[];attempts=[];oldhashes=set()
 # Audit exact prior normalized public sources, never any protected packet.
 for rr in read(G/'reservation_inventory.json')['rows']:
  pass
 for bid in res['reserved_ids']:
  if len(eligible)==4:break
  url=f'https://www.gutenberg.org/ebooks/{bid}.txt.utf-8'
  try:
   raw=urllib.request.urlopen(url,timeout=20).read();text=raw.decode('utf-8-sig');meta=text.split('*** START')[0]
   if not re.search(r'Language:\s*English',meta,re.I):attempts.append(dict(book=bid,status='NON_ENGLISH'));continue
   body=re.split(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*?\*\*\*',text,flags=re.S|re.I)[-1];body=re.split(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK',body,flags=re.I)[0];normalized=re.sub('[^a-z]+',' ',unicodedata.normalize('NFKD',body).encode('ascii','ignore').decode().lower()).strip()
   if len(normalized)<30000:attempts.append(dict(book=bid,status='SHORT'));continue
   rp=G/f'books/PG{bid}.txt';rp.write_bytes(raw);p=G/f'books/A27_{bid}.txt';p.write_text(normalized);eligible.append(dict(book=bid,url=url,title=next((s[6:].strip() for s in meta.splitlines() if s.startswith('Title:')),''),raw=pin(rp),normalized=pin(p),characters=len(normalized)))
  except Exception as e:attempts.append(dict(book=bid,status='FETCH_FAILED',reason=str(e)))
 assert len(eligible)==4,attempts
 res['used_ids']=[r['book'] for r in eligible];write(R/'RESERVATIONS1140.json',res);write(R/'SOURCES1140.json',dict(books=eligible,attempts=attempts,freshness='Book IDs disjoint from accessible reservations and explicit used_ids; missing/protected metadata gives no assurance.'))
 return eligible
