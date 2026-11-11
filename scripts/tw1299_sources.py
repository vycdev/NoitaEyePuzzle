"""Owned public prose reservations, same alias checks as1292."""
from tw1299_run import *

def reserve_sources():
 clock('sources_before');subprocess.run(['git','fetch','origin','main'],check=True,timeout=60);prior=audit();books=[];attempts=[]
 _,page=fetch('https://fi.wikisource.org/wiki/Luokka:Novellit','fi_category.html')
 seen_pages=set()
 for page_index in range(10):
  links=[html.unescape(v).split('#')[0] for v in re.findall(r'href="([^"]*pagefrom=[^"]*)"',page)]
  links=[v for v in links if v not in seen_pages]
  if not links:break
  link=links[0];seen_pages.add(link)
  parts=urllib.parse.urlsplit(link)
  url='https://fi.wikisource.org'+parts.path+'?'+urllib.parse.urlencode(urllib.parse.parse_qsl(parts.query))
  _,extra=fetch(url,'fi_category_next'+str(page_index)+'.html')
  page+='\n'+extra
 candidates=list(dict.fromkeys(html.unescape(urllib.parse.unquote(v[6:])).replace('_',' ') for v in re.findall(r'href="(/wiki/[^"#]+)"',page) if ':' not in urllib.parse.unquote(v[6:])))
 for title in reversed(candidates):
  if sum(b['language']=='fi' for b in books)==1:break
  if not available(title,prior) or title=='Etusivu':continue
  try:
   u='https://fi.wikisource.org/wiki/'+urllib.parse.quote(title.replace(' ','_'));p,h=fetch(u,'WS_'+hashlib.sha256(title.encode()).hexdigest()[:12]+'.html')
   aliases=sorted(set(map(int,re.findall(r'gutenberg.org/(?:etext/|ebooks/|files/|cache/epub/)(\d+)',h))))
   assert not set(aliases)&set(prior['numeric']),'PG_ALIAS_USED'
   links=sorted(set(html.unescape(v) for v in re.findall(r'href="([^"]+)"',h) if any(z in v for z in ('gutenberg.org','runeberg.org'))));assert all(norm(v) not in prior['strings'] for v in links),'LINKED_ALIAS_USED'
   ps=[html.unescape(re.sub('<[^>]+>','',v)).strip() for v in re.findall(r'<p\b[^>]*>(.*?)</p>',h,re.S)];ps=[v for v in ps if len(v)>160 and len(v.split())>25];body='\n\n'.join(ps)+'\n';assert len(normalize(body))>=12000,'SHORT'
   counts=collections.Counter(re.findall('[a-zåäö]+',body.lower()));assert counts['ja']>=10 and counts['ja']>3*counts['och'],'NOT_FI'
   i=sum(b['language']=='fi' for b in books);bp=G/'books'/f'new_fi{i}.txt';bp.write_text(body)
   books.append(dict(id='WS:fi:'+title.replace(' ','_'),title=title,language='fi',url=u,raw=pin(p),body=pin(bp),PG_aliases=aliases,provider_links=links,index=i,role='stage1'))
   print('RESERVED',title,flush=True)
  except Exception as e:attempts.append(dict(title=title,error=str(e)));print('SKIP_FI',title,str(e),flush=True)
 assert sum(b['language']=='fi' for b in books)>=1,'NEED_ONE_FI'
 for bid in range(76750,77000):
  if sum(b['language']=='en' for b in books)==1:break
  if bid in prior['numeric']:continue
  try:
   u=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';p,s=fetch(u,f'PG{bid}.txt')
   lo=re.search(r'\*\*\* START OF .*?\*\*\*',s);hi=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert lo and hi,'NO_MARKERS';head=s[:lo.start()]
   assert re.search(r'^Language:\s*(.+)',head,re.M)[1].strip()=='English','NOT_EN'
   title=re.search(r'^Title:\s*(.+)',head,re.M)[1].strip();assert available(title,prior),'TITLE_USED'
   assert not re.search(r'poem|magazine|journal|history|manual|science|guide|dictionary|report|essays|biograph|papers|how to|craft|vol\.',title,re.I),'NOT_PROSE'
   mp,mh=fetch(f'https://www.gutenberg.org/ebooks/{bid}',f'PG{bid}_metadata.html');subs=[html.unescape(re.sub('<[^>]+>','',v)).strip() for v in re.findall(r'<a[^>]*href="/ebooks/subject/[^>]*>(.*?)</a>',mh,re.S)]
   assert any(re.search('fiction|stories',v,re.I) for v in subs),'NOT_NARRATIVE';body=s[lo.end():hi.start()];assert len(normalize(body))>=12000,'SHORT'
   i=sum(b['language']=='en' for b in books);bp=G/'books'/f'new_en{i}.txt';bp.write_text(body)
   books.append(dict(id='PG:'+str(bid),title=title,language='en',url=u,raw=pin(p),body=pin(bp),metadata=pin(mp),PG_aliases=[bid],subjects=subs,index=i,role='stage1'));print('RESERVED',bid,title,flush=True)
  except Exception as e:attempts.append(dict(id=bid,error=str(e)));print('SKIP_EN',bid,str(e),flush=True)
 assert sum(b['language']=='en' for b in books)>=1,'NEED_ONE_EN'
 assert len(set(norm(b['title']) for b in books))==len(books)
 dump('RESERVATIONS',dict(books=books,attempts=attempts,audit_revision=prior['revision'],audit_files=len(prior['files']),audit_bulk=pin(G/'source_audit.json'),scope='Unused exact provider IDs, normalized titles, visible PG/Runeberg aliases; 1 unused stage1 work per language. All independent from frozen1283 training and heldout works.'))
 clock('sources_after')
if __name__=="__main__":reserve_sources()
