"""ACTJOB: pinned engine reconstruction and exact-token public prose reservations."""
from aj1241_common import *
import urllib.request, urllib.parse
from html.parser import HTMLParser

class Paragraphs(HTMLParser):
 def __init__(self):super().__init__();self.depth=0;self.skip=0;self.out=[]
 def handle_starttag(self,t,attrs):
  d=dict(attrs)
  if t=='div':
   if self.depth:self.depth+=1
   elif 'mw-parser-output' in d.get('class',''):self.depth=1
  if self.depth:
   if t in ('script','style','table'):self.skip+=1
   if t in ('p','li','h1','h2','h3'):self.out.append('\n\n')
 def handle_endtag(self,t):
  if self.depth:
   if t in ('script','style','table'):self.skip=max(0,self.skip-1)
   if t=='p':self.out.append('\n\n')
   if t=='div':self.depth-=1
 def handle_data(self,s):
  if self.depth and not self.skip:self.out.append(s.replace('\n',' '))

def normalize(s):return ' '.join(re.sub('[^a-z]+',' ',unicodedata.normalize('NFKD',s.lower()).encode('ascii','ignore').decode()).split())
def fetch(url,p):
 if not p.exists():p.write_bytes(urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 (Noita puzzle public prose research)'}),timeout=20).read())
 return p.read_text(encoding='utf-8-sig')

def audit():
 # Only committed RESERVATIONS blobs are opened; no working-tree discovery in scratch/results.
 head=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip();names=subprocess.check_output(['git','ls-tree','-r','--name-only',head],text=True).splitlines();ids=set();titles=set();meta=[]
 def walk(x,k=''):
  if isinstance(x,dict):
   for a,b in x.items():walk(b,a)
  elif isinstance(x,list):
   for v in x:walk(v,k)
  elif type(x)==int and 0<x<100000:ids.add('PG:'+str(x))
  elif isinstance(x,str):
   if 'title'in k.lower():titles.add(norm(x))
   for m in re.finditer(r'(?<![A-Za-z0-9])PG[: ]?(\d{1,6})(?!\d)',x,re.I):ids.add('PG:'+str(int(m[1])))
   for m in re.finditer(r'gutenberg.org/(?:cache/epub/|ebooks/|files/)(\d+)',x):ids.add('PG:'+str(int(m[1])))
   for m in re.finditer(r'(?<![A-Za-z0-9])RB:([A-Za-z0-9_./-]+)',x):ids.add('RB:'+m[1].rstrip('/.'))
   for m in re.finditer(r'https?://fi.wikisource.org/wiki/([^\s"<>]+)',x):ids.add('WS:'+urllib.parse.unquote(m[1]).replace('_',' '))
   if x.startswith('WS:'):ids.add('WS:'+urllib.parse.unquote(re.sub(r'^WS:(?:fi:)?','',x)).replace('_',' '))
 for p in names:
  if 'RESERVATIONS'not in Path(p).name.upper():continue
  st=re.findall(r'(?<!\d)(1\d{3})(?!\d)',Path(p).name)
  if st and max(map(int,st))>1240:continue
  raw=subprocess.check_output(['git','show',head+':'+p])
  try:walk(json.loads(raw))
  except (json.JSONDecodeError,UnicodeDecodeError):walk(raw.decode())
  meta.append(dict(path=p,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
 write(G/'reservation_audit.json',dict(commit=head,ids=sorted(ids),titles=sorted(titles),files=meta))
 dump('RESERVATION_AUDIT1241',dict(commit=head,files=len(meta),IDs=len(ids),titles=len(titles),metadata=meta,bulk=pin(G/'reservation_audit.json'),rule='Exact tokens from every committed RESERVATIONS through1240, including pushed running-lane pins; no substring filtering.'))
 return ids,titles

def main():
 for d in ('books','pins','inputs','evaluator','outputs','runs','controls'):(G/d).mkdir(parents=True,exist_ok=True)
 clock('stage0_start');disk('stage0_start');ids,titles=audit();books=[];attempts=[]
 if (R/'RESERVATIONS1241.json').exists() and not (R/'INITIAL_RESERVATIONS1241.json').exists():
  shutil.copyfile(R/'RESERVATIONS1241.json',R/'INITIAL_RESERVATIONS1241.json')
 fi=['Maailman murjoma','Helsinkiin','Hellmannin herra','Yksin','Papin rouva','Papin tytär','Rautatie','Juha','Muistatko?','Katajainen kansani','Omatunto','Lastuja I','Lastuja II','Lastuja III','Lastuja IV','Lastuja V','Lastuja VI','Lastuja VII','Kevät ja takatalvi','Minkä mitäkin Tyrolista','Minkä mitäkin Italiasta','Samalla lailla kai kävisi meilläkin','Suurin totuus','Esimerkin vuoksi','Suomen lippu','Kuvia ja kuvaelmia','Kylän lapsia','Suomalaisia','Rikkaita ja köyhiä','Hanna','Salakari','Köyhää kansaa','Lain mukaan','Kauppa-Lopo','Agnes','Ihmeellisten saari']
 for title in fi:
  if sum(b['language']=='FI'for b in books)==4:break
  if 'WS:'+title in ids or norm(title)in titles:continue
  clock('source_selection');url='https://fi.wikisource.org/wiki/'+urllib.parse.quote(title.replace(' ','_'));stem='FI_'+hashlib.sha256(title.encode()).hexdigest()[:12];p=G/'books'/(stem+'.html')
  try:
   s=fetch(url,p);assert 'lang="fi"'in s
   parser=Paragraphs();parser.feed(s);body=html.unescape(''.join(parser.out));parts=[]
   if len(body)<1800:
    # Wikisource novels use a contents page plus named chapter pages. Keep one
    # whole novel as one reserved book; chapters are not independent sources.
    for href in dict.fromkeys(re.findall(r'href="([^"]+)"',s)):
     u=urllib.parse.urljoin(url,html.unescape(href));v=urllib.parse.urlparse(u)
     sub=urllib.parse.unquote(v.path.removeprefix('/wiki/')).replace('_',' ')
     if v.netloc!='fi.wikisource.org' or not sub.startswith((title+':',title+'/')) or v.fragment:continue
     assert 'WS:'+sub not in ids and norm(sub)not in titles,'RESERVED_CHAPTER'
     qp=G/'books'/(stem+'_'+hashlib.sha256(sub.encode()).hexdigest()[:10]+'.html');sp=fetch(u,qp);pp=Paragraphs();pp.feed(sp);bp=html.unescape(''.join(pp.out));parts.append(dict(book='WS:'+sub,url=u,raw=pin(qp)));body+='\n\n'+bp
     assert len(parts)<=80,'CHAPTER_CAP'
   ct=collections.Counter(re.findall('[a-zåäö]+',body.lower()))
   assert len(body)>1800 and ct['ja']>=4 and ct['ja']>3*ct['och']
   pg={'PG:'+str(int(v))for v in re.findall(r'gutenberg\.org/(?:ebooks/|files/|cache/epub/)(\d+)',s)};assert not pg&ids,'RESERVED_CROSS_REFERENCE'
   q=G/'books'/(stem+'.body.txt');q.write_text(body)
   candidate=dict(book='WS:'+title,title=title,language='FI',url=url,kind='public narrative or essay',body=pin(q),raw=pin(p),chapters=parts,paragraphs=len(re.findall(r'\n\s*\n',body)))
   from aj1241_pilot import paragraph_trees
   trees,n=paragraph_trees(candidate);assert trees,'NO_NATURAL_PARAGRAPH_TREE'
   books.append(candidate)
   titles.add(norm(title));print('SOURCE',books[-1]['book'],len(body),flush=True)
  except Exception as e:attempts.append(dict(title=title,error=repr(e)))
 assert len(books)==4,attempts
 for n in range(75708,78000):
  if len(books)==8:break
  if 'PG:'+str(n)in ids:continue
  stem='PG'+str(n);p=G/'books'/(stem+'.txt');url=f'https://www.gutenberg.org/cache/epub/{n}/pg{n}.txt'
  try:
   s=fetch(url,p);a=re.search(r'\*\*\* START OF .*?\*\*\*',s);z=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert a and z;h=s[:a.start()];assert re.search(r'^Language:\s*(.+)',h,re.M)[1].strip()=='English';title=re.search(r'^Title:\s*(.+)',h,re.M)[1].strip();assert norm(title)not in titles;body=s[a.end():z.start()];assert len(body)>20000;q=G/'books'/(stem+'.body.txt');q.write_text(body)
   candidate=dict(book='PG:'+str(n),title=title,language='EN',url=url,kind='public prose',raw=pin(p),body=pin(q));trees,natural=paragraph_trees(candidate);assert trees,'NO_NATURAL_PARAGRAPH_TREE';assert not any(w in title.lower()for w in('courtesy','recipes','poems','verse','lyrics')),'NON_NARRATIVE_OR_ESSAY_SOURCE'
   work=lambda t:re.sub(r',?\s*vol\.?\s*\d+.*','',t,flags=re.I).strip()
   assert all(work(title)!=work(b['title'])for b in books),'SIBLING_VOLUME_SAME_WORK'
   books.append(candidate);titles.add(norm(title));print('SOURCE',books[-1]['book'],title,flush=True)
  except Exception as e:attempts.append(dict(book=n,error=repr(e)))
  assert len(attempts)<150,'SOURCE_ATTEMPT_CAP'
 for lang in ('EN','FI'):
  for j,b in enumerate([b for b in books if b['language']==lang]):b['role']='development'if j<2 else'held_back_gate'
 dump('SOURCES1241',dict(utc=utc(),books=books,attempts=attempts,training='Only pilot sources; four held-back books excluded from training and all pilot plants.'))
 for rev,p in [('02816852c','results/coreskel3_1225_20261109/SKELETON1225.json'),('55d68d544','scripts/s3c1230_base_root.py'),('55d68d544','results/s3cont_1230_20261109/PINS1230.json')]:
  (G/'pins'/Path(p).name).write_bytes(subprocess.check_output(['git','show',rev+':'+p]))
 dump('PINS1241',dict(utc=utc(),ACTDEC='b002da3ae',S3='02816852c',roots_parents='55d68d544',A27_rule='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69',start=START.isoformat(),deadline=END.isoformat(),allowlist='Pinned ad1238 sources; 28 named known-key packets/four derived faults; committed model/source receipts; fresh public prose. Eye/parents ciphertext may only be opened by a submitted frozen job after its own gate passes. No ot1240 variants or receipts opened.'))
 dump('RESERVATIONS1241',dict(utc=utc(),books=books,seeds=[1241000000000,1241009999999],before_any_plant=True,audit=pin(R/'RESERVATION_AUDIT1241.json')))
 checkpoint('stage0 reserve fresh sources and seeds before plants')
 print('SETUP_RESERVATIONS_PUSHED',flush=True)
if __name__=='__main__':main()
