"""Reserve fresh natural prose, checking public provider aliases before controls."""
from rw1264_common import *
import html, urllib.request, urllib.parse

def norm(s):
 return re.sub('[^a-z0-9]+',' ',unicodedata.normalize('NFKD',html.unescape(urllib.parse.unquote(str(s)))).lower().encode('ascii','ignore').decode()).strip()
def audit():
 rev=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip()
 paths=[p for p in subprocess.check_output(['git','ls-tree','-r','--name-only',rev],text=True).splitlines() if not p.startswith(('scratch/','raw/','truth/')) and '/generated/' not in p and re.search(r'(^|_)(?:RESERVATIONS?|SOURCES?|NOVELTY)(?=\d|_|\.|$)',Path(p).name,re.I) and Path(p).suffix in ('.json','.jsonl','.md')]
 nums=set();titles=set();strings=set();files=[]
 def visit(x,k=''):
  if isinstance(x,dict):
   for kk,v in x.items():
    if kk not in ('metadata','pins','files'):visit(v,kk)
  elif isinstance(x,list):
   for v in x:visit(v,k)
  elif type(x)==int:nums.add(x)
  elif isinstance(x,str):
   strings.add(norm(x));strings.add(norm(re.sub(r'^WS:(fi:)?','',x)))
   if 'title' in k.lower():titles.add(norm(x))
   nums.update(map(int,re.findall(r'(?:gutenberg.org/(?:etext/|ebooks/|files/|cache/epub/)|PG[:_ -]?)(\d+)',x,re.I)))
   if x.isdigit():nums.add(int(x))
 blob=subprocess.check_output(['git','cat-file','--batch'],input=''.join(rev+':'+p+'\n' for p in paths).encode());cursor=0
 for p in paths:
  end=blob.index(b'\n',cursor);size=int(blob[cursor:end].split()[2]);cursor=end+1;b=blob[cursor:cursor+size];cursor+=size+1
  files.append(dict(path=p,sha256=hashlib.sha256(b).hexdigest()))
  if p.endswith('.json'):visit(json.loads(b))
  elif p.endswith('.jsonl'):
   for line in b.decode().splitlines():visit(json.loads(line))
  else:visit(b.decode())
 out=dict(revision=rev,numeric=sorted(nums),titles=sorted(titles),strings=sorted(strings),files=files)
 write(G/'source_audit.json',out);return out

def fetch(u,name):
 p=G/'books'/name
 if not p.exists():
  req=urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 (public prose puzzle research)'})
  p.write_bytes(urllib.request.urlopen(req,timeout=30).read())
 return p,p.read_text(encoding='utf-8-sig')
def available(title,a):
 n=norm(title)
 return n not in a['titles'] and n not in a['strings']
def reserve():
 clock('stage0_source_before');a=audit();books=[];attempts=[]
 # Separate narrative works. Provider aliases are collected from the live source.
 candidates=['Aalto-järveläiset','Eero Villi','Ensimmäiset markkinat','Eräs Puijolla käynti','Juhana Flemingin viimeinen päivä','Jäykät mielet','Katri ja Matti','Antti ja hänen Ystävänsä','Eräänä sunnuntaina','Hyvä omatunto']
 for title in candidates:
  if len(books)==2:break
  if not available(title,a):attempts.append(dict(title=title,error='PREVIOUS_TITLE'));continue
  try:
   u='https://fi.wikisource.org/wiki/'+urllib.parse.quote(title.replace(' ','_'))
   p,h=fetch(u,'WS_'+hashlib.sha256(title.encode()).hexdigest()[:12]+'.html')
   aliases=sorted(set(map(int,re.findall(r'gutenberg.org/(?:etext/|ebooks/|files/|cache/epub/)(\d+)',h))))
   assert not set(aliases)&set(a['numeric']),'PG_ALIAS_USED'
   links=sorted(set(html.unescape(v) for v in re.findall(r'href="([^"]+)"',h) if any(z in v for z in ('gutenberg.org','runeberg.org'))))
   assert all(norm(v) not in a['strings'] for v in links),'PROVIDER_ALIAS_USED'
   # Keep paragraphs, not navigation, bibliographic metadata or headings.
   ps=[html.unescape(re.sub('<[^>]+>','',v)).strip() for v in re.findall(r'<p\b[^>]*>(.*?)</p>',h,re.S)]
   ps=[v for v in ps if len(v)>160 and len(v.split())>25]
   assert len(ps)>=10,'SHORT_OR_INDEX'
   counts=collections.Counter(re.findall('[a-zåäö]+',' '.join(ps).lower()))
   assert counts['ja']>=10 and counts['ja']>3*counts['och'],'FI_LANGUAGE'
   bp=G/'books'/f'fi{len(books)}.txt';bp.write_text('\n\n'.join(ps)+'\n')
   b=dict(id='WS:fi:'+title.replace(' ','_'),title=title,language='fi',url=u,raw=pin(p),body=pin(bp),PG_aliases=aliases,provider_links=links,paragraphs=len(ps),genre='natural narrative prose')
   books.append(b);print('RESERVED',b['id'],len(ps),flush=True)
  except Exception as e:attempts.append(dict(title=title,error=str(e)));print('SKIP_FI',title,str(e),flush=True)
 assert len(books)==2,'NEED_TWO_FI'
 for bid in range(75940,76080):
  if len(books)==4:break
  if bid in a['numeric']:continue
  try:
   u=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';p,s=fetch(u,f'PG{bid}.txt')
   lo=re.search(r'\*\*\* START OF .*?\*\*\*',s);hi=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert lo and hi,'NO_MARKERS'
   head=s[:lo.start()];assert re.search(r'^Language:\s*(.+)',head,re.M)[1].strip()=='English','NOT_EN'
   title=re.search(r'^Title:\s*(.+)',head,re.M)[1].strip();assert available(title,a),'TITLE_USED'
   assert not re.search('poem|magazine|journal|history|manual|science|guide|dictionary|report|essays|biograph|papers|how to|craft|vol\\.',title,re.I),'NOT_PROSE'
   mp,mh=fetch(f'https://www.gutenberg.org/ebooks/{bid}',f'PG{bid}_metadata.html')
   subs=[html.unescape(re.sub('<[^>]+>','',v)).strip() for v in re.findall(r'<a[^>]*href="/ebooks/subject/[^>]*>(.*?)</a>',mh,re.S)]
   assert any(re.search('fiction|stories',v,re.I) for v in subs),'NOT_NARRATIVE'
   bp=G/'books'/f'en{sum(b["language"]=="en" for b in books)}.txt';bp.write_text(s[lo.end():hi.start()])
   books.append(dict(id='PG:'+str(bid),title=title,language='en',url=u,raw=pin(p),body=pin(bp),metadata=pin(mp),subjects=subs,genre='narrative prose'))
   print('RESERVED',bid,title,flush=True)
  except Exception as e:attempts.append(dict(id=bid,error=str(e)));print('SKIP_EN',bid,str(e),flush=True)
 assert len(books)==4
 for lang in ('en','fi'):
  for i,b in enumerate(v for v in books if v['language']==lang):b['book_index']=i
 dump('SOURCES1264',dict(books=books,attempts=attempts,audit_revision=a['revision'],audit_files=len(a['files']),before_any_control=True))
 dump('RESERVATIONS1264',dict(books=books,before_any_control=True,source_audit_bulk=pin(G/'source_audit.json'),audit_files=a['files'],alias_scope='Exact PG IDs, normalized whole titles, WS IDs and all retained public PG/Runeberg links; prior source and novelty records at origin/main. No author-level independence claimed.'))
 clock('stage0_source_checkpoint',books=len(books),metadata_files=len(a['files']))
if __name__=='__main__':reserve()
