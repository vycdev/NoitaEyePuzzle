"""Exact committed reservations and cross-provider narrative source preflight."""
from sp1265_common import *
import html, urllib.request, urllib.parse, unicodedata
def norm(s):return re.sub('[^a-z0-9]+',' ',unicodedata.normalize('NFKD',html.unescape(urllib.parse.unquote(str(s)))).lower().encode('ascii','ignore').decode()).strip()
def audit():
 rev=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip();paths=[p for p in subprocess.check_output(['git','ls-tree','-r','--name-only',rev],text=True).splitlines()if not p.startswith('results/tcsupport_1265_20261110/')and re.search(r'(^|_)(?:RESERVATIONS?|SOURCES?)(?=\d|_|\.|$)',Path(p).name,re.I)and Path(p).suffix in ('.json','.jsonl','.md')];nums=set();titles=set();strings=set();files=[]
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
 clock('stage0_setup');a=audit();write(G/'audit.json',a);books=[];attempts=[]
 cp,ch=fetch('https://fi.wikisource.org/wiki/Luokka:Novellit','discovery_novellit.html')
 candidates=list(dict.fromkeys(html.unescape(urllib.parse.unquote(v[6:])).replace('_',' ') for v in re.findall(r'href="(/wiki/[^"#]+)"',ch)if ':'not in urllib.parse.unquote(v[6:])))
 candidates=[v for v in candidates if v not in ('Etusivu',)]
 for title in candidates:
  if len(books)==4:break
  if norm(title) in a['titles'] or norm(title) in a['strings'] or norm(title.split(' (')[0])in {norm(t.split(' (')[0])for t in a['titles']} or title=='Aikyn (Koskela)':continue
  try:
   u='https://fi.wikisource.org/wiki/'+urllib.parse.quote(title.replace(' ','_'));p,h=fetch(u,'WS_'+sha(title.encode())[:12]+'.html')
   aliases=sorted(set(map(int,re.findall(r'gutenberg.org/(?:etext/|ebooks/|files/|cache/epub/)(\d+)',h))));assert not set(aliases)&set(a['numeric']),'RESERVED_PG_ALIAS'
   links=[html.unescape(v) for v in re.findall(r'href="([^"]+)"',h) if any(z in v for z in ('runeberg.org','gutenberg.org'))];assert all(norm(v)not in a['strings'] for v in links),'RESERVED_PROVIDER_ALIAS'
   ps=[html.unescape(re.sub('<[^>]+>','',v)).strip() for v in re.findall(r'<p\b[^>]*>(.*?)</p>',h,re.S)];ps=[v for v in ps if len(v)>160 and len(v.split())>25];assert len(ps)>=6,'TOO_SHORT'
   counts=collections.Counter(re.findall('[a-zåäö]+',' '.join(ps).lower()));assert counts['ja']>=5 and counts['ja']>3*counts['och'],'LANGUAGE'
   bp=G/'books'/('FI'+str(len(books))+'.json');write(bp,ps);books.append(dict(id='WS:fi:'+title.replace(' ','_'),title=title,url=u,language='FI',body=pin(bp),raw=pin(p),PG_aliases=aliases,provider_links=links,paragraphs=len(ps)))
   print('RESERVE_FI',title,aliases,len(ps),flush=True)
  except Exception as e:attempts.append(dict(title=title,error=str(e)));print('skipFI',title,str(e),flush=True)
 assert len(books)==4,'NEED_FOUR_FI'
 for bid in range(75940,76200):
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
 assert len(books)==8 and len({norm(b['title'])for b in books})==8
 for lang in ('EN','FI'):
  for i,b in enumerate(v for v in books if v['language']==lang):b['role']='pilot'if i<2 else'cohort'
 dump('SOURCES1265',dict(utc=utc(),books=books,attempts=attempts))
 dump('RESERVATIONS1265',dict(utc=utc(),before_any_plant=True,books=books,audit_revision=a['revision'],metadata=a['files'],through_step=1264,scope='Exact IDs, normalized whole titles, retained provider aliases; no unlinked translation/anthology independence claim.'))
 pins=[]
 for path in subprocess.check_output(['git','ls-tree','-r','--name-only','328310bfc','scripts'],text=True).splitlines():
  if Path(path).name.startswith('wf1261_'):
   b=subprocess.check_output(['git','show','328310bfc:'+path]);pins.append(dict(path=path,commit='328310bfc',sha256=sha(b),bytes=len(b)))
 deps=[pin(p)for p in sorted((G/'frozen').iterdir())if p.is_file()]
 dump('PINS1265',dict(utc=utc(),source_commit='328310bfc',pins=pins,frozen_dependencies=deps,encoder='sp1265_model: unchanged W(s) physical/pull/decoder and key law from1261',certifier='sp1265_sat: unchanged1261 exact support-s clauses and replay',start=START.isoformat(),deadline=DEADLINE.isoformat(),allowlist=['pinned1261scripts and frozen dependencies','committed source/reservation metadata','generated/wf1261/inputs,width6outputs,answers','generated/wd1259/inputs,width6and8outputs,answers','new owned step1265 files'],owned=['scripts/sp1265_*','generated/sp1265','results/tcsupport_1265_20261110','notes/TCSUPPORT_20261110.md','notes/pending/step1265_IDEAS_ROWS.md']))
 dump('NOVELTY1265',dict(utc=utc(),before_any_fresh_plant=True,model='W(s), known whole text and card names, k26; no shared-base model',diagnosis='Frozen1261 support recalls top s+m, m0,2,4,8; exact candidate-superset ablations m2,4,8 at300s on graded1261s6/1259s6,s8.',decision='Supersets if exact certifies within300s at some m and recall>=.95 per case; otherwise exact-s discrete-support EM with likelihood-accepted support moves and restarts. If neither viable, explain and stop.',checks='10full knownkey,tiny exact sets,fitted small s6,8,12,old1261s5,2faults;stop any failure.',ladder='s6,8 then12,16 if8passes;2plants2shufflecontrols;600s inclusive;plant movedtop1>=.9,control<=.1,both exact replay. Stop firstfailure.',cohort='Only largestpassing>=6:4freshplants2nulls;seal before answers',budget_seconds=600,workers=2,threads_per_worker=1,no_eye=True,no_gate_credit=True,seeds=[1265000000000,1265009999999]))
 (ROOT/'notes/TCSUPPORT_20261110.md').write_text('# TCSUPPORT — step 1265\n\nStart 2026-11-10T17:03:02Z; deadline20:33:02Z. Stage0 reservations and pins precede fresh plants. Synthetic puzzles only; diagnosis pending.\n')
 dump('STAGE0_1265',dict(utc=utc(),elapsed=clock('stage0_complete')));checkpoint('NOVELTY1265 and eight exact source reservations before fresh plants')
if __name__=='__main__':main()
