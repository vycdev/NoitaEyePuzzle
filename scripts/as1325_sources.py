"""Alias-checked, disjoint public prose for HEAVYMOVE synthetic plants."""
from as1325_run import *
import urllib.request, urllib.parse
# Extract only metadata-audit/fetch helpers; importing old modules would write foreign paths.
nodes=[n for n in ast.parse((ROOT/'scripts/rw1264_sources.py').read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'norm','audit','fetch','available'}]
exec(compile(ast.Module(body=nodes,type_ignores=[]),'rw1264_metadata_helpers','exec'),globals())
def reserve(stage="pilot"):
 target_fi=2 if stage=="pilot"else 4;target_en=2 if stage=="pilot"else 6
 clock('sources_'+stage+'_before',launch=True);a=audit();books=[];attempts=[]
 if stage!='pilot':
  for b in read(R/'RESERVATIONS_pilot.json')['books']:
   a['titles'].append(norm(b['title']));a['strings'].append(norm(b['id']));a['numeric'].extend(b['PG_aliases'])
 _,page=fetch('https://fi.wikisource.org/wiki/Luokka:Novellit','fi_category.html');seen=set()
 for ix in range(12):
  links=[html.unescape(v).split('#')[0]for v in re.findall(r'href="([^"]*pagefrom=[^"]*)"',page)];links=[v for v in links if v not in seen]
  if not links:break
  link=links[0];seen.add(link);u=urllib.parse.urlsplit(link);url='https://fi.wikisource.org'+u.path+'?'+urllib.parse.urlencode(urllib.parse.parse_qsl(u.query))
  _,extra=fetch(url,'fi_category_next'+str(ix)+'.html');page+='\n'+extra
 candidates=list(dict.fromkeys(html.unescape(urllib.parse.unquote(v[6:])).replace('_',' ')for v in re.findall(r'href="(/wiki/[^"#]+)"',page)if ':'not in urllib.parse.unquote(v[6:])))
 # Start in a different alphabetical region from concurrent source selectors.
 candidates=sorted(candidates,key=lambda v:hashlib.sha256(('ASSIGNROUND1325'+v).encode()).hexdigest())
 for title in candidates:
  if sum(b['language']=='fi'for b in books)==target_fi:break
  if not available(title,a)or title=='Etusivu':continue
  try:
   u='https://fi.wikisource.org/wiki/'+urllib.parse.quote(title.replace(' ','_'));p,h=fetch(u,'WS_'+hashlib.sha256(title.encode()).hexdigest()[:12]+'.html')
   aliases=sorted(set(map(int,re.findall(r'gutenberg.org/(?:etext/|ebooks/|files/|cache/epub/)(\d+)',h))));assert not set(aliases)&set(a['numeric']),'PG_ALIAS_USED'
   links=sorted(set(html.unescape(v)for v in re.findall(r'href="([^"]+)"',h)if any(z in v for z in ('gutenberg.org','runeberg.org'))));assert all(norm(v)not in a['strings']for v in links),'LINKED_ALIAS_USED'
   ps=[html.unescape(re.sub('<[^>]+>','',v)).strip()for v in re.findall(r'<p\b[^>]*>(.*?)</p>',h,re.S)];body='\n\n'.join(v for v in ps if len(v)>160 and len(v.split())>25)+'\n';assert len(normalize(body))>=6000,'SHORT'
   c=collections.Counter(re.findall('[a-zåäö]+',body.lower()));assert c['ja']>=10 and c['ja']>3*c['och'],'NOT_FI'
   ix=sum(b['language']=='fi'for b in books);bp=G/'books'/f'fi{ix}.txt';bp.write_text(body)
   books.append(dict(id='WS:fi:'+title.replace(' ','_'),title=title,language='fi',url=u,raw=pin(p),body=pin(bp),PG_aliases=aliases,provider_links=links,index=ix));print('RESERVED',title,flush=True)
  except Exception as e:attempts.append(dict(title=title,error=str(e)))
 candidates_en=['The Stone Ship','The Derelict','The Thing in the Weeds','The Voice in the Night','The Terror of the Water-Tank','The Haunted Pampero','The Shamraken Homeward-Bounder','The Valley of Spiders','The Flowering of the Strange Orchid','The Red Room (Wells)']
 for title in candidates_en:
  if sum(b['language']=='en'for b in books)==target_en:break
  aliases_titles=[title]+(['The Mystery of the Ship in the Night']if title=='The Stone Ship'else[])
  if not all(available(t,a)for t in aliases_titles):attempts.append(dict(title=title,error='TITLE_OR_ALIAS_RESERVED'));continue
  try:
   u='https://en.wikisource.org/wiki/'+urllib.parse.quote(title.replace(' ','_'));p,h=fetch(u,'EN_WS_'+hashlib.sha256(title.encode()).hexdigest()[:12]+'.html')
   aliases=sorted(set(map(int,re.findall(r'gutenberg.org/(?:etext/|ebooks/|files/|cache/epub/)(\d+)',h))));assert not set(aliases)&set(a['numeric']),'PG_ALIAS_USED'
   links=sorted(set(html.unescape(v)for v in re.findall(r'href="([^"]+)"',h)if any(z in v for z in ('gutenberg.org','runeberg.org'))));assert all(norm(v)not in a['strings']for v in links),'LINKED_ALIAS_USED'
   ps=[html.unescape(re.sub('<[^>]+>','',v)).strip()for v in re.findall(r'<p\b[^>]*>(.*?)</p>',h,re.S)];body='\n\n'.join(v for v in ps if len(v)>160 and len(v.split())>25)+'\n';assert len(normalize(body))>=6000,'SHORT'
   ix=sum(b['language']=='en'for b in books);bp=G/'books'/f'en{ix}.txt';bp.write_text(body)
   books.append(dict(id='WS:en:'+title.replace(' ','_'),title=title,title_aliases=aliases_titles,language='en',url=u,raw=pin(p),body=pin(bp),PG_aliases=aliases,provider_links=links,index=ix));print('RESERVED_EN',title,flush=True)
  except Exception as e:attempts.append(dict(title=title,error=str(e)));print('SKIP_EN',title,str(e),flush=True)
 dump('SOURCE_DISCOVERY_'+stage,dict(books=books,attempts=attempts))
 assert all(sum(b['language']==l for b in books)==n for l,n in [('en',target_en),('fi',target_fi)]),'NEED_DISJOINT_WORKS'
 child(['git','-c','pack.threads=1','fetch','origin','main'],'source_refetch',60);latest=audit()
 assert not [b['id']for b in books if not available(b['title'],latest)or set(b['PG_aliases'])&set(latest['numeric'])or any(norm(v)in latest['strings']for v in b.get('provider_links',[]))],'RESERVATION_RACE'
 dump('RESERVATIONS_'+stage,dict(books=books,audit_revision=latest['revision'],audit_metadata_files=len(latest['files']),audit_bulk=pin(G/'source_audit.json'),explicit_exclusions=[v for v in latest['files']if any(x in v['path']for x in ('1298','1313','1315','1319'))],aliases='Exact public provider IDs, normalized titles, visible PG/Runeberg links; no author-level independence claimed.',reserved_before_plants=True))
 clock('sources_checkpoint');print('SOURCES_PASS',flush=True)

def plants(stage='pilot'):
 clock('plants_'+stage+'_before');books=read(R/('RESERVATIONS_'+stage+'.json'))['books']
 dump('PROTOCOL_'+stage,dict(utc=utc(),solver=[pin(ROOT/'scripts/as1325_run.py'),pin(ROOT/'scripts/as1325_search.cpp')],lambda_freeze=pin(R/'LAMBDA_FREEZE.json'),LM=[pin(G/f'lm_{l}.bin')for l in ('en','fi')],model='29 cards,27 letters; unknown names; supplied floor(29j/27) readers; letter0 identity; no adjacent equal outputs; reset nine messages.',source='Unchanged1283 tree/copy/edit geometry on fresh alias-checked prose.',priors='W8: uniform over support<=8 then no-double rejection; free: uniform permutations then no-double rejection. Uniform names.',rounding='Exact all-permutation assignment of log marginals plus fixed-point bonus. W8 uses frozen penalty escalation until support<=8; not an exact hard-cardinality optimizer.',smoother='Unchanged1283 prefix-only projected smoother,120s/480sweeps; unchangedLM/annealer/evaluator/seed1283; only native randomrow law changes.',budget_seconds=CAP,workers=2,success='>=1007/1027, legal law-specific key, exact independent9-message physical replay, all supplied letters; certifies all residuals as ciphertext-equivalent.',gate='Whole pilot requires>=3/4 certificates; else stop.75% pass>=3/4 per law; null must be unreadable.',selection='Unchanged1283 best complete physical candidate byLM else highest objective. Pair outputs hashed/sealed before evaluator reads answers. Synthetic development, no owner-gate or Eye-run credit.',null='75% prefix supplied from shuffled source, same geometry and model; character-language readability review frozen from1321; legal certificate expected and harmless when text is unreadable.',readability='Use unchanged1321 manual review: all nine bodies must contain coherent passages to count readable; scattered short words are insufficient. No numeric threshold selected or tuned.'))
 rows=[]
 def make_one(tag,b,seed,law,shuffled=False):
  pt,draws=source((ROOT/b['body']['path']).read_text(),seed,shuffled);key,tries=broadkey(seed+10**13,law);ct=encrypt(pt,key,29)
  p=dict(n=29,a=27,readers=readers(29),ciphertext=ct,crib=[[x for x in row]for row in pt],language=b['language'])
  assert certificate(p,key,pt,law)and all(x!=y for row in ct for x,y in zip(row,row[1:]))
  a=dict(key=key,plaintext=pt,seed=seed,law=law,book=b['id'],draw_offsets=draws,rejection_attempts=tries)
  write(G/'inputs'/(tag+'.json'),p);write(G/'answers'/(tag+'.json'),a)
  rows.append(dict(tag=tag,law=law,language=b['language'],book=b['id'],input=pin(G/'inputs'/(tag+'.json')),answer=pin(G/'answers'/(tag+'.json')),supports=list(map(support,key['T']))))
 if stage=='pilot':
  for li,law in enumerate(('W8','free')):
   for lang in ('en','fi'):
    b=next(b for b in books if b['language']==lang and b['index']==li)
    make_one('pilot_'+law+'_'+lang,b,1325101+10*li+(lang=='fi'),law)
 else:
  assert read(R/'PILOT.json')['passes']>=3
  for li,law in enumerate(('W8','free')):
   for lang in ('en','fi'):
    for i in range(2):
     b=next(b for b in books if b['language']==lang and b['index']==li*2+i)
     make_one('p75_'+law+'_'+lang+str(i),b,1325201+100*li+10*(lang=='fi')+i,law)
   b=next(b for b in books if b['language']=='en'and b['index']==4+li)
   make_one('null_'+law,b,1325501+li,law,True)
  for lang in ('en','fi'):
   for loc in ('inputs','answers'):shutil.copyfile(OLD/loc/('l_'+lang+'.json'),G/loc/('narrow_'+lang+'.json'))
  for tag in ('w4_en1','w4_fi0','w4_fi1'):
   for loc in ('inputs','answers'):shutil.copyfile(OLD/loc/(tag+'.json'),G/loc/(tag+'.json'))
 dump('PLANTS_'+stage,dict(utc=utc(),plants=rows));clock('plants_'+stage+'_checkpoint')

if __name__=='__main__':
 priority()
 if sys.argv[1]=='reserve':reserve(sys.argv[2]if len(sys.argv)>2 else'pilot')
 elif sys.argv[1]=='plants':plants(sys.argv[2]if len(sys.argv)>2 else'pilot')
