"""Public prose reservations, exact provider/title/visible-alias checks."""
from tr1313_common import *
import urllib.request,urllib.parse
defs(ROOT/'scripts/rw1264_sources.py',{'norm','audit','fetch','available'},globals())
def push():
 for _ in range(12):
  if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],timeout=60).returncode==0:return
  subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True,timeout=60)
 raise RuntimeError('PUSH_FAILED')
def reserve(attempt=0):
 clock('source_reservation_before');subprocess.run(['git','fetch','origin','main'],check=True,timeout=60);prior=audit();books=[];attempts=[]
 restricted=next(v for v in prior['files'] if v['path']=='results/tctime_1298_20261111/LONGJOB_RESERVATIONS.json')
 _,page=fetch('https://fi.wikisource.org/wiki/Luokka:Novellit','fi_category.html');seen=set()
 for page_index in range(10):
  links=[html.unescape(v).split('#')[0] for v in re.findall(r'href="([^"]*pagefrom=[^"]*)"',page)];links=[v for v in links if v not in seen]
  if not links:break
  link=links[0];seen.add(link);parts=urllib.parse.urlsplit(link);url='https://fi.wikisource.org'+parts.path+'?'+urllib.parse.urlencode(urllib.parse.parse_qsl(parts.query))
  _,extra=fetch(url,'fi_category_next'+str(page_index)+'.html');page+='\n'+extra
 candidates=list(dict.fromkeys(html.unescape(urllib.parse.unquote(v[6:])).replace('_',' ') for v in re.findall(r'href="(/wiki/[^"#]+)"',page) if ':' not in urllib.parse.unquote(v[6:])))
 for title in candidates:
  if sum(b['language']=='fi' for b in books)==5:break
  if not available(title,prior) or title=='Etusivu':continue
  if LIMIT-clock('source_fi_candidate',title=title)<8400:break
  try:
   u='https://fi.wikisource.org/wiki/'+urllib.parse.quote(title.replace(' ','_'));p,h=fetch(u,'WS_'+hashlib.sha256(title.encode()).hexdigest()[:12]+'.html')
   aliases=sorted(set(map(int,re.findall(r'gutenberg.org/(?:etext/|ebooks/|files/|cache/epub/)(\d+)',h))));assert not set(aliases)&set(prior['numeric']),'PG_ALIAS_USED'
   links=sorted(set(html.unescape(v) for v in re.findall(r'href="([^"]+)"',h) if any(z in v for z in ('gutenberg.org','runeberg.org'))));assert all(norm(v) not in prior['strings'] for v in links),'LINKED_ALIAS_USED'
   ps=[html.unescape(re.sub('<[^>]+>','',v)).strip() for v in re.findall(r'<p\b[^>]*>(.*?)</p>',h,re.S)];body='\n\n'.join(v for v in ps if len(v)>160 and len(v.split())>25)+'\n';assert len(normalize(body))>=12000,'SHORT'
   counts=collections.Counter(re.findall('[a-zåäö]+',body.lower()));assert counts['ja']>=10 and counts['ja']>3*counts['och'],'NOT_FI'
   i=sum(b['language']=='fi' for b in books);bp=G/'books'/f'new_fi{i}.txt';bp.write_text(body)
   books.append(dict(id='WS:fi:'+title.replace(' ','_'),title=title,language='fi',url=u,raw=pin(p),body=pin(bp),PG_aliases=aliases,provider_links=links,index=i,role='pilot' if i<2 else 'fresh' if i<4 else 'wrong_text_null'));print('RESERVED',title,flush=True)
  except Exception as e:attempts.append(dict(title=title,error=str(e)))
 for bid in range(67196,74000):
  if sum(b['language']=='en' for b in books)==5:break
  if bid in prior['numeric']:continue
  if LIMIT-clock('source_en_candidate',id=bid)<8400:break
  try:
   u=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';p,s=fetch(u,f'PG{bid}.txt');lo=re.search(r'\*\*\* START OF .*?\*\*\*',s);hi=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert lo and hi,'NO_MARKERS';head=s[:lo.start()]
   assert re.search(r'^Language:\s*(.+)',head,re.M)[1].strip()=='English','NOT_EN';title=re.search(r'^Title:\s*(.+)',head,re.M)[1].strip();assert available(title,prior),'TITLE_USED'
   assert not re.search(r'poem|magazine|journal|history|manual|science|guide|dictionary|report|essays|biograph|papers|how to|craft|vol\.',title,re.I),'NOT_PROSE'
   mp,mh=fetch(f'https://www.gutenberg.org/ebooks/{bid}',f'PG{bid}_metadata.html');subs=[html.unescape(re.sub('<[^>]+>','',v)).strip() for v in re.findall(r'<a[^>]*href="/ebooks/subject/[^>]*>(.*?)</a>',mh,re.S)];assert any(re.search('fiction|stories',v,re.I) for v in subs),'NOT_NARRATIVE'
   body=s[lo.end():hi.start()];assert len(normalize(body))>=12000,'SHORT';i=sum(b['language']=='en' for b in books);bp=G/'books'/f'new_en{i}.txt';bp.write_text(body)
   books.append(dict(id='PG:'+str(bid),title=title,language='en',url=u,raw=pin(p),body=pin(bp),metadata=pin(mp),PG_aliases=[bid],subjects=subs,index=i,role='pilot' if i<2 else 'fresh' if i<4 else 'wrong_text_null'));print('RESERVED',bid,title,flush=True)
  except Exception as e:attempts.append(dict(id=bid,error=str(e)))
 dump('SOURCE_DISCOVERY',dict(utc=utc(),books=books,attempts=attempts,range_correction='Initial77700..78199 menu contained only IDs already present in prior reservation/discovery metadata; no EN fetch or plant occurred. Expanded unused-ID pool before any pilot generation.'))
 assert all(sum(b['language']==lang for b in books)>=2 for lang in ('en','fi')),'SOURCE_RESERVATION_INCOMPLETE'
 assert len(set(norm(b['title']) for b in books))==len(books)
 subprocess.run(['git','fetch','origin','main'],check=True,timeout=60);latest=audit()
 conflicts=[b['id'] for b in books if not available(b['title'],latest) or set(b['PG_aliases'])&set(latest['numeric']) or any(norm(v) in latest['strings'] for v in b.get('provider_links',[]))]
 if conflicts:
  event('SOURCE_CONFLICTS',dict(attempt=attempt,conflicts=conflicts,revision=latest['revision']));assert attempt<3,'SOURCE_RESERVATION_RACE_TIME_LIMIT'
  return reserve(attempt+1)
 prior=latest;restricted=next(v for v in prior['files'] if v['path']=='results/tctime_1298_20261111/LONGJOB_RESERVATIONS.json')
 dump('RESERVATIONS1313',dict(books=books,attempts=attempts,audit_revision=prior['revision'],audit_files=len(prior['files']),audit_bulk=pin(G/'source_audit.json'),excluded1298_reservation=restricted,scope='Exact provider IDs, normalized whole titles, visible PG/Runeberg links. Includes all tracked1298 reservation metadata; no1298 job-clone access. Sources reserved before new plants; no author-level independence claimed.'))
 clock('source_reservation_after');checkpoint('source reservations before new plants');push()
if __name__=='__main__':reserve()
