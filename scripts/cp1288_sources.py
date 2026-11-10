"""Exact committed reservations and cross-provider narrative source preflight."""
from cp1288_common import *
import html, urllib.request, urllib.parse, unicodedata
def norm(s):return re.sub('[^a-z0-9]+',' ',unicodedata.normalize('NFKD',html.unescape(urllib.parse.unquote(str(s)))).lower().encode('ascii','ignore').decode()).strip()
def audit():
 rev=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip();paths=[p for p in subprocess.check_output(['git','ls-tree','-r','--name-only',rev],text=True).splitlines()if not p.startswith('results/tcpool_1288_20261110/')and re.search(r'(^|_)(?:RESERVATIONS?|SOURCES?)(?=\d|_|\.|$)',Path(p).name,re.I)and Path(p).suffix in ('.json','.jsonl','.md')];nums=set();titles=set();strings=set();files=[]
 def visit(x,k=''):
  if isinstance(x,dict):
   for kk,v in x.items():
    if kk not in ('audit','metadata','pins','files','attempts'):visit(v,kk)
  elif isinstance(x,list):
   for v in x:visit(v,k)
  elif type(x)==int:nums.add(x)
  elif isinstance(x,str):
   strings.add(norm(x));strings.add(norm(re.sub(r'^WS:(fi:)?','',x)))
   if 'title'in k.lower():titles.add(norm(x))
   nums.update(map(int,re.findall(r'(?:gutenberg.org/(?:etext/|ebooks/|files/|cache/epub/)|PG[:_ -]?)(\d+)',x,re.I)))
   if x.isdigit():nums.add(int(x))
 blob=subprocess.check_output(['git','cat-file','--batch'],input=''.join(rev+':'+p+'\n' for p in paths).encode());cursor=0
 for p in paths:
  end=blob.index(b'\n',cursor);size=int(blob[cursor:end].split()[2]);cursor=end+1;b=blob[cursor:cursor+size];cursor+=size+1;files.append(dict(path=p,sha256=sha(b)))
  if p.endswith('.json'):visit(json.loads(b))
  elif p.endswith('.jsonl'):
   for line in b.decode().splitlines():visit(json.loads(line))
  else:visit(b.decode())
 return dict(revision=rev,numeric=sorted(nums),titles=sorted(titles),strings=sorted(strings),files=files)
def fetch(u,name):
 p=G/'books'/name
 if not p.exists():p.write_bytes(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 (public domain prose puzzle research)'}),timeout=25).read())
 return p,p.read_text(encoding='utf-8-sig')
def main():
 clock('stage3_sources');subprocess.run(['git','-c','pack.threads=1','fetch','origin','main'],check=True);a=audit();write(G/'audit.json',a);books=[];attempts=[];blocked_bases=set()
 cp,ch=fetch('https://fi.wikisource.org/wiki/Luokka:Novellit','discovery_novellit.html')
 candidates=list(dict.fromkeys(html.unescape(urllib.parse.unquote(v[6:])).replace('_',' ') for v in re.findall(r'href="(/wiki/[^"#]+)"',ch)if ':'not in urllib.parse.unquote(v[6:])))
 candidates=[v for v in candidates if v not in ('Etusivu',)]
 for title in candidates:
  if len(books)==4:break
  if norm(title.split(' (')[0])in blocked_bases:continue
  if norm(title) in a['titles'] or norm(title) in a['strings'] or norm(title.split(' (')[0])in {norm(t.split(' (')[0])for t in a['titles']} or title=='Aikyn (Koskela)':continue
  try:
   u='https://fi.wikisource.org/wiki/'+urllib.parse.quote(title.replace(' ','_'));p,h=fetch(u,'WS_'+sha(title.encode())[:12]+'.html')
   aliases=sorted(set(map(int,re.findall(r'gutenberg.org/(?:etext/|ebooks/|files/|cache/epub/)(\d+)',h))));assert not set(aliases)&set(a['numeric']),'RESERVED_PG_ALIAS'
   links=[html.unescape(v) for v in re.findall(r'href="([^"]+)"',h) if any(z in v for z in ('runeberg.org','gutenberg.org'))];assert all(norm(v)not in a['strings'] for v in links),'RESERVED_PROVIDER_ALIAS'
   ps=[html.unescape(re.sub('<[^>]+>','',v)).strip() for v in re.findall(r'<p\b[^>]*>(.*?)</p>',h,re.S)];ps=[v for v in ps if len(v)>160 and len(v.split())>25];assert len(ps)>=6,'TOO_SHORT'
   counts=collections.Counter(re.findall('[a-zåäö]+',' '.join(ps).lower()));assert counts['ja']>=5 and counts['ja']>3*counts['och'],'LANGUAGE'
   bp=G/'books'/('FI_'+sha(title.encode())[:12]+'.json');write(bp,ps);books.append(dict(id='WS:fi:'+title.replace(' ','_'),title=title,url=u,language='FI',body=pin(bp),raw=pin(p),PG_aliases=aliases,provider_links=links,paragraphs=len(ps)))
   print('RESERVE_FI',title,aliases,len(ps),flush=True)
  except Exception as e:
   attempts.append(dict(title=title,error=str(e)));print('skipFI',title,str(e),flush=True)
   if 'ALIAS'in str(e):blocked_bases.add(norm(title.split(' (')[0]))
 assert len(books)==4,'NEED_FOUR_FI'
 for bid in list(range(76000,76200))+list(range(75000,75900)):
  if len(books)==8:break
  if bid in a['numeric']:continue
  try:
   u=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';p,s=fetch(u,f'PG{bid}.txt');lo=re.search(r'\*\*\* START OF .*?\*\*\*',s);hi=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert lo and hi
   head=s[:lo.start()];assert re.search(r'^Language:\s*(.+)',head,re.M)[1].strip()=='English';title=re.search(r'^Title:\s*(.+)',head,re.M)[1].strip();assert norm(title)not in a['titles'] and norm(title)not in a['strings']
   assert not re.search('poem|magazine|journal|history|manual|science|guide|dictionary|report|essays|biograph|papers|how to|craft|vol\\.',title,re.I)
   mp,mh=fetch(f'https://www.gutenberg.org/ebooks/{bid}',f'PG{bid}_metadata.html');subjects=[html.unescape(re.sub('<[^>]+>','',v)).strip()for v in re.findall(r'<a[^>]*href="/ebooks/subject/[^>]*>(.*?)</a>',mh,re.S)];assert any(re.search('fiction|stories',v,re.I)for v in subjects),'NOT_NARRATIVE'
   links=sorted(set(html.unescape(v)for v in re.findall(r'href="([^"]+)"',mh)if any(z in v for z in ('wikisource.org','runeberg.org'))));assert all(norm(v)not in a['strings']for v in links),'PROVIDER_ALIAS'
   ps=[v for v in re.split(r'\n\s*\n',s[lo.end():hi.start()])if len(v)>200 and len(v.split())>35];assert len(ps)>35
   bp=G/'books'/f'PG{bid}.json';write(bp,ps);books.append(dict(id='PG:'+str(bid),title=title,language='EN',url=u,body=pin(bp),raw=pin(p),paragraphs=len(ps),subjects=subjects,metadata=pin(mp),provider_links=links));print('RESERVE_EN',bid,title,flush=True)
  except Exception as e:attempts.append(dict(id=bid,error=str(e)))
 write(G/'source_attempts.json',dict(books=books,attempts=attempts,blocked_title_bases=sorted(blocked_bases)))
 assert len(books)==8 and len({norm(b['title'])for b in books})==8
 for lang in ('EN','FI'):
  for i,b in enumerate(v for v in books if v['language']==lang):b['role']='pilot'if i<2 else'cohort'
 dump('SOURCES',dict(utc=utc(),books=books,attempts=attempts))
 dump('RESERVATIONS',dict(utc=utc(),before_any_plant=True,books=books,audit_revision=a['revision'],metadata=a['files'],through_step=1287,scope='Exact IDs, normalized whole titles, retained provider aliases; no unlinked translation/anthology independence claim.'))
 clock('source_reservations_complete');checkpoint('Reserve eight new public works before fresh plants')
if __name__=='__main__':main()
