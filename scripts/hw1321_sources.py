"""Alias-checked, disjoint public prose for HEAVYMOVE synthetic plants."""
from hw1321_run import *
import urllib.request, urllib.parse
# Extract only metadata-audit/fetch helpers; importing old modules would write foreign paths.
nodes=[n for n in ast.parse((ROOT/'scripts/rw1264_sources.py').read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'norm','audit','fetch','available'}]
exec(compile(ast.Module(body=nodes,type_ignores=[]),'rw1264_metadata_helpers','exec'),globals())
def reserve():
 clock('sources_before',launch=True);a=audit();books=[];attempts=[]
 _,page=fetch('https://fi.wikisource.org/wiki/Luokka:Novellit','fi_category.html');seen=set()
 for ix in range(12):
  links=[html.unescape(v).split('#')[0]for v in re.findall(r'href="([^"]*pagefrom=[^"]*)"',page)];links=[v for v in links if v not in seen]
  if not links:break
  link=links[0];seen.add(link);u=urllib.parse.urlsplit(link);url='https://fi.wikisource.org'+u.path+'?'+urllib.parse.urlencode(urllib.parse.parse_qsl(u.query))
  _,extra=fetch(url,'fi_category_next'+str(ix)+'.html');page+='\n'+extra
 candidates=list(dict.fromkeys(html.unescape(urllib.parse.unquote(v[6:])).replace('_',' ')for v in re.findall(r'href="(/wiki/[^"#]+)"',page)if ':'not in urllib.parse.unquote(v[6:])))
 # Start in a different alphabetical region from concurrent source selectors.
 candidates=sorted(candidates,key=lambda v:hashlib.sha256(('HEAVYMOVE1321'+v).encode()).hexdigest())
 for title in candidates:
  if sum(b['language']=='fi'for b in books)==4:break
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
 for bid in range(74630,75600):
  if sum(b['language']=='en'for b in books)==5:break
  if bid in a['numeric']:continue
  try:
   u=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';p,s=fetch(u,f'PG{bid}.txt');lo=re.search(r'\*\*\* START OF .*?\*\*\*',s);hi=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert lo and hi,'NO_MARKERS';head=s[:lo.start()]
   assert re.search(r'^Language:\s*(.+)',head,re.M)[1].strip()=='English','NOT_EN';title=re.search(r'^Title:\s*(.+)',head,re.M)[1].strip();assert available(title,a),'TITLE_USED'
   assert not re.search(r'poem|magazine|journal|history|manual|science|guide|dictionary|report|essays|biograph|papers|how to|craft|vol\.',title,re.I),'NOT_PROSE'
   mp,mh=fetch(f'https://www.gutenberg.org/ebooks/{bid}',f'PG{bid}_metadata.html');subs=[html.unescape(re.sub('<[^>]+>','',v)).strip()for v in re.findall(r'<a[^>]*href="/ebooks/subject/[^>]*>(.*?)</a>',mh,re.S)];assert any(re.search('fiction|stories',v,re.I)for v in subs),'NOT_NARRATIVE'
   body=s[lo.end():hi.start()];assert len(normalize(body))>=12000,'SHORT';ix=sum(b['language']=='en'for b in books);bp=G/'books'/f'en{ix}.txt';bp.write_text(body)
   books.append(dict(id='PG:'+str(bid),title=title,language='en',url=u,raw=pin(p),body=pin(bp),metadata=pin(mp),PG_aliases=[bid],subjects=subs,index=ix));print('RESERVED',bid,title,flush=True)
  except Exception as e:attempts.append(dict(id=bid,error=str(e)))
 dump('SOURCE_DISCOVERY',dict(books=books,attempts=attempts))
 assert all(sum(b['language']==l for b in books)==n for l,n in [('en',5),('fi',4)]),'NEED_NINE_DISJOINT_WORKS'
 child(['git','fetch','origin','main'],'source_refetch',60);latest=audit()
 assert not [b['id']for b in books if not available(b['title'],latest)or set(b['PG_aliases'])&set(latest['numeric'])or any(norm(v)in latest['strings']for v in b.get('provider_links',[]))],'RESERVATION_RACE'
 dump('RESERVATIONS',dict(books=books,audit_revision=latest['revision'],audit_metadata_files=len(latest['files']),audit_bulk=pin(G/'source_audit.json'),explicit_exclusions=[v for v in latest['files']if any(x in v['path']for x in ('1298','1313','1315','1319'))],aliases='Exact public provider IDs, normalized titles, visible PG/Runeberg links; no author-level independence claimed.',reserved_before_plants=True))
 clock('sources_checkpoint');print('SOURCES_PASS',flush=True)

def plants():
 clock('plants_before');books=read(R/'RESERVATIONS.json')['books'];rows=[]
 dump('PROTOCOL',dict(utc=utc(),solver=[pin(ROOT/'scripts/hw1321_run.py'),pin(ROOT/'scripts/hw1321_search.cpp')],LM=[pin(G/f'lm_{l}.bin')for l in ('en','fi')],W4='support<=4; letter0 identity; same exact729 no-double constraints; supplied standard29-card A27 readers floor(29j/27)',names='unknown',plant_prior='Uniform221474 moves per nonzero letter, reject no-double violations, require>=8 outside narrow; uniform names. Same1283 opening/copy geometry and independently drawn public prose.',budget=1200,workers=2,pass_rule='>=1007/1027 correct; independent legal exact all-nine replay and all supplied letters. Residuals certified by alternative plaintext and legal key on identical ciphertext.',gates='Whole pilot>=2/4 permits75%;75%>=3/4 permitsStage3. No Eye run in this task.',rounding='All221474 W4 moves exact, vectorized log-marginal score; no topK.',smoother='Original1283 <=120s/480 sweeps joint projected prefix smoother unchanged; full-text pilot supplies all1027 characters. All runs seed1283.',selection='Retain highest-LM physically complete candidate else objective, unchanged1283. Outputs sealed per pair before answer-based grading; development suite, no owner-gate credit.',null='Shuffle corpus letters before same opening geometry and W4 encryption; solver gets0 supplied characters so null cannot inherit readable prefix.'))
 for lang in ('en','fi'):
  bb=sorted([b for b in books if b['language']==lang],key=lambda b:b['index'])
  for i in range(2):rows.append(make(f'w4_{lang}{i}',bb[i],1321001+(lang=='fi')*100+i,'W4'))
  rows.append(make('l_'+lang,bb[2],1321301+(lang=='fi'),'L1249'))
  rows.append(make('fresh_'+lang,bb[3],1321401+(lang=='fi'),'W4'))
 b=next(b for b in books if b['language']=='en'and b['index']==4);rows.append(make('shuffle',b,1321501,'W4',fraction=0,shuffled=True))
 # Two W4 known-key native/one-hot-rounding controls; exact push and pull replay.
 checks=[]
 for lang in ('en','fi'):
  tag='w4_'+lang+'0';p=read(G/'inputs'/(tag+'.json'));a=read(G/'answers'/(tag+'.json'));k=a['key'];p['crib']=a['plaintext'];native_input(p,G/'tmp'/(tag+'.in'));wp=G/'tmp'/(tag+'.warm');keyfile(wp,k)
  child([G/'wide',G/'tmp'/(tag+'.in'),G/f'lm_{lang}.bin',G/'tmp'/(tag+'.out'),0,1283,wp],'w4_roundtrip_'+lang,15);o=parse(G/'tmp'/(tag+'.out'));assert o['key']==k and o['plaintext']==a['plaintext']and certificate(p,k,o['plaintext'])
  Q=np.full((29,29),1e-12);T=np.full((27,29,29),1e-12)
  for r,g in enumerate(k['q']):Q[g,r]=1
  for j in range(27):
   for r,v in enumerate(k['T'][j]):T[j,r,v]=1
  path=G/'tmp'/(tag+'.npz');np.savez(path,Q=Q,T=T);assert round_w4(path,str(wp)+'.rounded')==k
  # Fault injection: a bad glyph/deck, too-large move and wrong text must not certify.
  bad=json.loads(json.dumps(k));bad['q'][0],bad['q'][1]=bad['q'][1],bad['q'][0];assert not certificate(p,bad,a['plaintext'])
  bad=json.loads(json.dumps(k));bad['T'][1]=list(range(29));bad['T'][1][:5]=[1,2,3,4,0];assert not legal(bad,29)
  checks.append(dict(language=lang,characters=1027,known_key_roundtrip=True,onehot_exact_rounding=True,faults_rejected=2))
 dump('PLANTS',dict(status='PASS',plants=rows,roundtrips=checks,rejection_rate=sum(r['rejections']for r in rows)/sum(r['draws']for r in rows),counts='Rejection denominator includes27accepted rows per key, fixed identity row counted once.'))
 clock('plants_checkpoint');print('PLANTS_PASS',flush=True)

if __name__=='__main__':
 priority()
 if sys.argv[1]=='reserve':reserve()
 elif sys.argv[1]=='plants':plants()
