"""Exact reservation audit, fresh public prose and immutable ACTDEC pins."""
from ad1238_common import *
import urllib.request,urllib.parse
from html.parser import HTMLParser
class Text(HTMLParser):
 def __init__(self):super().__init__();self.parts=[];self.skip=0
 def handle_starttag(self,t,a):
  if t in ('script','style'):self.skip+=1
 def handle_endtag(self,t):
  if t in ('script','style'):self.skip-=1
 def handle_data(self,d):
  if not self.skip:self.parts.append(d)
def fetch(url,p):
 p=Path(p)
 if not p.exists():p.write_bytes(urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'ACTDEC1238 public-domain prose research'}),timeout=25).read())
 return p.read_bytes().decode('utf-8-sig')
def audit():
 head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();names=subprocess.check_output(['git','ls-tree','-r','--name-only',head],text=True).splitlines();ids=set();titles=set();meta=[]
 def walk(x,k=''):
  if isinstance(x,dict):
   for a,b in x.items():walk(b,a)
  elif isinstance(x,list):
   for v in x:walk(v,k)
  elif type(x)==int and 0<x<100000:ids.add('PG:'+str(x))
  elif isinstance(x,str):
   if 'title'in k.lower():titles.add(norm(x))
   for m in re.finditer(r'(?<![A-Za-z0-9])PG[: ]?(\d{1,6})(?!\d)',x,re.I):ids.add('PG:'+str(int(m[1])))
   for m in re.finditer(r'gutenberg.org/(?:cache/epub/|ebooks/)(\d+)',x):ids.add('PG:'+str(int(m[1])))
   for m in re.finditer(r'(?<![A-Za-z0-9])RB:([A-Za-z0-9_./-]+)',x):ids.add('RB:'+m[1].rstrip('/.'))
   for m in re.finditer(r'https?://fi.wikisource.org/wiki/([^\s"<>]+)',x):ids.add('WS:'+urllib.parse.unquote(m[1]).replace('_',' '))
   if x.startswith('WS:'):ids.add('WS:'+urllib.parse.unquote(x[3:]).replace('_',' '))
 for p in names:
  if 'RESERVATIONS'not in Path(p).name.upper():continue
  st=re.findall(r'(?<!\d)(1\d{3})(?!\d)',Path(p).name)
  if st and max(map(int,st))>1237:continue
  raw=subprocess.check_output(['git','show',head+':'+p])
  try:walk(json.loads(raw))
  except (json.JSONDecodeError,UnicodeDecodeError):walk(raw.decode('utf-8'))
  meta.append(dict(path=p,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
 out=dict(commit=head,metadata=meta,ids=sorted(ids),titles=sorted(titles),rule='Every committed filename containing RESERVATIONS through1237; exact numeric/PG/RB/WS tokens and normalized whole titles. Conservative numeric union. No substring ID filtering.')
 write(G/'reservation_audit.json',out);dump('RESERVATION_AUDIT1238',dict(commit=head,files=len(meta),IDs=len(ids),titles=len(titles),audit=pin(G/'reservation_audit.json'),metadata=meta));return ids,titles

def main():
 for d in ('tmp','cache','books','pins','inputs','evaluator','outputs','runs'): (G/d).mkdir(parents=True,exist_ok=True)
 (G/'.gitignore').write_text('*\n!.gitignore\n');clock('stage0_start');disk('stage0');ids,titles=audit();books=[];attempts=[]
 # Public essay/narrative candidates: whole-title checks also prevent reusing PG works.
 fi=['Hyvä päivä – kirvesvarsi','Hiukkanen Kalevalan runollisuudesta','Kotoinen kylyni','Realistisesta kirjallisuudesta sananen','Samalla lailla kai kävisi meilläkin','Suurin totuus','Esimerkin vuoksi','Maailman murjoma','Suomen lippu','Helsinkiin','Hellmannin herra','Yksin','Papin rouva','Papin tytär']
 for title in fi:
  if len([b for b in books if b['language']=='FI'])==4:break
  if 'WS:'+title in ids or norm(title)in titles:continue
  url='https://fi.wikisource.org/wiki/'+urllib.parse.quote(title.replace(' ','_'));stem='FI'+str(len(books));p=G/'books'/(stem+'.html')
  try:
   s=fetch(url,p);m=re.search(r'<div[^>]+(?:class="mw-parser-output"|id="mw-content-text")[^>]*>',s)
   if m:s=s[m.end():]
   s=re.split(r'<(?:div|footer)[^>]+(?:id="catlinks"|class="printfooter"|class="mw-footer")',s)[0];pa=Text();pa.feed(s);body=html.unescape(' '.join(pa.parts));ct=collections.Counter(re.findall('[a-zåäö]+',body.lower()));assert len(body)>1800 and ct['ja']>=4 and ct['ja']>ct['och']*3
   q=G/'books'/(stem+'.body.txt');q.write_text(body);books.append(dict(book='WS:'+title,title=title,language='FI',url=url,kind='public narrative or essay',body=pin(q),raw=pin(p),counts={k:ct[k]for k in('ja','oli','hän','että','och')}));titles.add(norm(title));print('SOURCE',books[-1]['book'],len(body),flush=True)
  except Exception as e:attempts.append(dict(title=title,error=repr(e)))
 assert len(books)==4,attempts
 for n in range(75700,78000):
  if len(books)==8:break
  if 'PG:'+str(n)in ids:continue
  stem='PG'+str(n);p=G/'books'/(stem+'.txt');url=f'https://www.gutenberg.org/cache/epub/{n}/pg{n}.txt'
  try:
   s=fetch(url,p);a=re.search(r'\*\*\* START OF .*?\*\*\*',s);z=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert a and z;h=s[:a.start()];assert re.search(r'^Language:\s*(.+)',h,re.M)[1].strip()=='English';title=re.search(r'^Title:\s*(.+)',h,re.M)[1].strip();assert norm(title)not in titles;body=s[a.end():z.start()];assert len(body)>20000;q=G/'books'/(stem+'.body.txt');q.write_text(body);books.append(dict(book='PG:'+str(n),title=title,language='EN',url=url,kind='public prose',raw=pin(p),body=pin(q)));titles.add(norm(title));print('SOURCE',books[-1]['book'],title,flush=True)
  except Exception as e:attempts.append(dict(book=n,error=repr(e)))
  if len(attempts)>100:raise RuntimeError('SOURCE_ATTEMPT_CAP')
 for lang in ('EN','FI'):
  for j,b in enumerate([b for b in books if b['language']==lang]):b['role']='development'if j<2 else'held_back_gate'
 dump('SOURCES1238',dict(utc=utc(),books=books,attempts=attempts,training='Only two development sources per language; held-back sources excluded from all language tables. Artificial copied action-word planting disclosed.'))
 pins=[]
 for rev,p in [('02816852c','results/coreskel3_1225_20261109/SKELETON1225.json'),('55d68d544','scripts/s3c1230_base_root.py'),('55d68d544','results/s3cont_1230_20261109/PINS1230.json')]:
  q=G/'pins'/Path(p).name;q.write_bytes(subprocess.check_output(['git','show',rev+':'+p]));pins.append(dict(commit=rev,source=p,local=pin(q)))
 for p in ['results/marathon111_1233_20261109/LATE_FREEZE1233.json','results/marathon111_1233_20261109/A27V3_1233.json','results/marathon111_1233_20261109/RARE_FIBER1233.json','results/marathon111_1233_20261109/LATE_NATIVE_CONTROLS1233.json'] :pins.append(pin(ROOT/p))
 dump('PINS1238',dict(utc=utc(),pins=pins,actual_bytes_opened=0,start=START.isoformat(),deadline=END.isoformat(),input_allowlist='Task sources; named1233code/receipts and28known-keydevelopment packets; S3 skeleton and opening tree; exact1230Eye/parents only in authorizedstage4 or tail necessary roots. All writes ACTDEC paths. Off-limits packets untouched.'))
 dump('RESERVATIONS1238',dict(utc=utc(),books=books,seeds=[1238000000000,1238009999999],before_any_plant=True,audit=pin(R/'RESERVATION_AUDIT1238.json')));dump('STAGE0_1238',dict(utc=utc(),elapsed=clock('stage0_complete'),disk_free=disk('stage0_complete'),plants_generated=0));checkpoint('stage0 pins fresh sources and reservations before plants')
if __name__=='__main__':main()
