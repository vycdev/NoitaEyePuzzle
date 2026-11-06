"""Joined natural windows with design-independent same-parity bridges."""
from cy1135_grammar import *
ALPH=ABC
# Copy the pure union-layout definitions into this owned namespace, without
# importing any historical runtime or creating its directories.
_source=(ROOT/'scripts/em1133_source.py').read_text()
_tree=ast.parse(_source);_nodes=[x for x in _tree.body if isinstance(x,ast.FunctionDef) and x.name in ['offset_order','base_source']]
_layout=ast.unparse(ast.Module(body=_nodes,type_ignores=[])).replace('range(29, 32)','range(28, 32)').replace('range(37, 49)','range(36, 49)').replace('range(24, 29)','range(24, 28)').replace('range(32, 37)','range(32, 36)').replace('five-character','four-character')
assert 'range(24, 29)' not in _layout and 'range(32, 37)' not in _layout
exec(compile(_layout,'cy1135_owned_layout','exec'),globals())
@lru_cache(None)
def fours(corpus):
 d={}
 for p in range(len(corpus)-3):d.setdefault(tuple(map(ABC.index,corpus[p:p+4])),p)
 return tuple(sorted(d.items()))
def source(corpus,seed):
 pt,prov=base_source(corpus,seed);domain=fours(corpus);bridges=[]
 for gap,t in enumerate([24,32]):
  target=pt[0][t:t+4];chosen=None;tested=0
  for index in offset_order(len(domain),seed+700001+gap):
   word,pos=domain[index];tested+=1
   if any(a==b or a%2!=b%2 for a,b in zip(word,target)):continue
   if t==24 and word[0]==pt[2][24]:continue
   chosen=(word,pos);break
  if chosen is None:return None,dict(**prov,status='EXACT_FIXED_BASE_PARITY_BRIDGE_EMPTY',bridges=bridges+[dict(start=t,domain=len(domain),tested=tested)])
  word,pos=chosen;pt[1][t:t+4]=word;prov['windows'].append(dict(body=1,start=t,length=4,offset=pos,bridge=True));bridges.append(dict(start=t,target=target,alternative=list(word),domain=len(domain),tested=tested,offset=pos))
 assert all(pt[w['body']][w['start']:w['start']+w['length']]==list(map(ABC.index,corpus[w['offset']:w['offset']+w['length']])) for w in prov['windows'])
 assert all(lcp(pt[i],pt[j])==f for i,j,f in TREE)
 assert [a==b for a,b in zip(pt[0][:49],pt[1][:49])]==MASK
 assert all(a%2==b%2 for a,b in zip(pt[0][:49],pt[1][:49]))
 return pt,dict(prov,status='WITNESS',bridges=bridges,source_law='Verbatim normalized prose windows with disclosed artificial joins. Exhaust distinct natural four-grams at each gap, require matching parity and all four characters different; no mechanical/naming/recovery conditioning.')
def training_paths():
 choices=[]
 for bid in [11,84]:
  ps=[ROOT/f'generated/m91w1117/books/TRAIN{bid}.txt',ROOT.with_name('NoitaEyePuzzle-lane3')/f'generated/m93_1126/books/TRAIN{bid}.txt',ROOT.with_name('NoitaEyePuzzle-lane3')/f'generated/m91w1117/books/TRAIN{bid}.txt']
  p=next((p for p in ps if p.exists()),None)
  if p is None:raise FileNotFoundError(f'TRAIN{bid} missing at exact permitted copies')
  choices.append(p)
 return choices

def fetch_books():
 import urllib.request,unicodedata
 res=read(R/'RESERVATIONS1135.json');eligible=[];attempts=[]
 for bid in res['reserved_ids']:
  if len(eligible)==2:break
  url=f'https://www.gutenberg.org/ebooks/{bid}.txt.utf-8'
  try:
   raw=urllib.request.urlopen(url,timeout=20).read();text=raw.decode('utf-8-sig');metadata=text[:text.find('*** START') if '*** START' in text else 6000]
   if not re.search(r'Language:\s*English',metadata,re.I):attempts.append(dict(book=bid,status='NON_ENGLISH_METADATA'));continue
   body=re.split(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*?\*\*\*',text,flags=re.S|re.I)[-1];body=re.split(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK',body,flags=re.I)[0]
   normalized=re.sub('[^a-z]+',' ',unicodedata.normalize('NFKD',body).encode('ascii','ignore').decode().lower()).strip()
   if len(normalized)<30000:attempts.append(dict(book=bid,status='SHORT'));continue
   p=G/f'books/PG{bid}.txt';p.write_bytes(raw);np_=G/f'books/A27_{bid}.txt';np_.write_text(normalized)
   eligible.append(dict(book=bid,url=url,title=next((s[6:].strip() for s in metadata.splitlines() if s.startswith('Title:')),'metadata retained'),raw=pin(p),normalized=pin(np_),characters=len(normalized)))
  except Exception as e:attempts.append(dict(book=bid,status='FETCH_FAILED',error=str(e)))
 assert len(eligible)==2,('NO_TWO_REGENERABLE_FRESH_BOOKS',attempts)
 res['used_ids']=[e['book'] for e in eligible];write(R/'RESERVATIONS1135.json',res);write(R/'POWER_SOURCES1135.json',dict(eligible=eligible,preflight=attempts,freshness='Disjoint from accessible committed audited used/reserved IDs. Protected or missing reservations supply no assurance. No prose-title identity outside declared metadata audit is claimed.'))
 return eligible
