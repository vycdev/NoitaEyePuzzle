"""Public prose sources, corpus-disjoint TRAIN/held-out sets, no Eye input."""
from cb1183_common import *
import urllib.request,unicodedata
BOOKS=[(11,'TRAIN','EN'),(84,'TRAIN','EN'),(61077,'HELDOUT','EN'),(72,'HELDOUT','EN'),(13663,'HELDOUT','FI'),(10480,'HELDOUT','FI')]
def norm(s):return re.sub('[^a-z]+',' ',unicodedata.normalize('NFKD',s.lower()).encode('ascii','ignore').decode()).strip()
def fetch():
 out=[]
 used=set(read(R/'RESERVATION_INVENTORY1183.json')['used_books'])
 for bid,role,lang in BOOKS:
  if role=='HELDOUT':assert bid not in used
  rawp=G/f'books/PG{bid}.raw.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
  if not rawp.exists():rawp.write_bytes(urllib.request.urlopen(url,timeout=40).read())
  raw=rawp.read_text(encoding='utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',raw);z=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert a and z
  header=raw[:a.start()];title=re.search(r'^Title:\s*(.+)',header,re.M);lg=re.search(r'^Language:\s*(.+)',header,re.M);assert lg and (('English' if lang=='EN'else'Finnish')in lg[1]),(bid,lg)
  text=norm(raw[a.end():z.start()]);p=G/f'books/PG{bid}.a27.txt';p.write_text(text);assert len(text)>10000
  out.append(dict(book=bid,title=title[1] if title else None,role=role,language=lang,url=url,raw=pin(rawp),normalized=pin(p),normalization='NFKD ASCII lowercase; maximal non-a-z runs become one space; strip. FI diacritics transliterate to a/o.'))
 write(R/'SOURCES1183.json',dict(books=out,heldout_disjoint_from_gates=True,inventory=pin(R/'RESERVATION_INVENTORY1183.json'),running_job_scope='No running-job files read; English Kalevala purpose not one of selected works'))
 return out
@functools.lru_cache(None)
class Corpus:
 def __init__(self,lang):
  self.rows=[]
  for x in read(R/'SOURCES1183.json')['books']:
   if x['role']!='HELDOUT'or x['language']!=lang:continue
   txt=(ROOT/x['normalized']['path']).read_text();self.rows.append((x['book'],txt,[m.start()for m in re.finditer(r'(?<![a-z])[a-z]',txt)if m.start()+140<len(txt)]))
  assert self.rows
 def draw(self,rng,n):
  bid,txt,starts=rng.choice(self.rows);off=rng.choice(starts)
  return txt[off:off+n],dict(book=bid,offset=off,length=n,word_boundary=True)
def source_packet(lang,seed):
 """Independent word-boundary prose continuations at each tree fork.
 Each new branch replaces its suffix by an independent continuous source window.
 Shared blocks (including the E1/W1 mask) are copied literally as declared;
 imposed fork/mask differences are rejection-sampled, never scored by K or LM.
 This is a segmented-source prior, not nine unedited continuous messages.
 """
 rng=random.Random(seed);c=Corpus(lang);rows=[];prov=[]
 for b,n in enumerate(L):
  s,p=c.draw(rng,n);rows.append(s);prov.append([dict(start=0,**p)])
 # Each body inherits the longest preceding required prefix, then starts a
 # new independent word-boundary continuation at its own fork.
 for b in range(1,9):
  f=max(fork(i,b)for i in range(b));i=next(i for i in range(b)if fork(i,b)==f)
  for attempt in range(10000):
   suffix,p=c.draw(rng,L[b]-f);s=rows[i][:f]+suffix
   if all(s[k]!=rows[j][k]for j,k in [(j,fork(j,b))for j in range(b)]):break
  else:raise RuntimeError('fork sampling exhausted')
  rows[b]=s;prov[b]=[dict(inherited_body=i,end=f),dict(start=f,**p)]
 # E1/W1 mask: replace the whole four unequal blocks with independent
 # word-boundary four-character pieces rejected at each required difference.
 for start,end,eq in [(24,28,False),(28,32,True),(32,36,False),(36,49,True)]:
  if eq:s=rows[0][start:end];p=dict(inherited_body=0)
  else:
   for attempt in range(10000):
    s,p=c.draw(rng,end-start)
    if all(x!=y for x,y in zip(s,rows[0][start:end])) and (start!=24 or s[0]!=rows[2][24]):break
   else:raise RuntimeError('mask sampling exhausted')
  rows[1]=rows[1][:start]+s+rows[1][end:];prov[1].append(dict(start=start,end=end,**p))
 assert all(next((t for t,(a,b)in enumerate(zip(rows[i],rows[j]))if a!=b),min(len(rows[i]),len(rows[j])))==f for i,j,f in TREE)
 assert [a==b for a,b in zip(rows[0][:49],rows[1][:49])]==MASK
 # Public aligned copied spans start after49 and do not affect COLUMNCARD.
 for group,starts in [([0,1,2],[54,57,60]),([3,4,5,6,7,8],[50,52,54,56,58,60])]:
  core=rows[group[0]][starts[0]:starts[0]+34]
  for b,st in zip(group[1:],starts[1:]):
   rows[b]=rows[b][:st]+core+rows[b][st+34:];prov[b].append(dict(start=st,length=34,inherited_body=group[0],inherited_start=starts[0]))
 return [[ABC.index(x)for x in s]for s in rows],prov
if __name__=='__main__':fetch()
