"""Exact committed reservations and cross-provider narrative source preflight."""
from bs1258_common import *
import html, urllib.request, urllib.parse, unicodedata
def norm(s):return re.sub('[^a-z0-9]+',' ',unicodedata.normalize('NFKD',html.unescape(urllib.parse.unquote(str(s)))).lower().encode('ascii','ignore').decode()).strip()
def audit():
 rev=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();paths=[p for p in subprocess.check_output(['git','ls-tree','-r','--name-only',rev],text=True).splitlines()if re.search(r'(^|_)RESERVATIONS?(?=\d|_|\.|$)',Path(p).name,re.I)and Path(p).suffix in ('.json','.jsonl','.md')];nums=set();titles=set();strings=set();files=[]
 def visit(x,k=''):
  if isinstance(x,dict):
   for kk,v in x.items():
    if kk not in ('audit','metadata','pins','files'):visit(v,kk)
  elif isinstance(x,list):
   for v in x:visit(v,k)
  elif type(x)==int:nums.add(x)
  elif isinstance(x,str):
   strings.add(norm(x));strings.add(norm(re.sub(r'^WS:(fi:)?','',x)))
   if 'title'in k.lower():titles.add(norm(x))
   nums.update(map(int,re.findall(r'(?:gutenberg.org/(?:etext/|ebooks/|files/|cache/epub/)|PG[:_ -]?)(\d+)',x,re.I)))
   if x.isdigit():nums.add(int(x))
 for p in paths:
  b=subprocess.check_output(['git','show',rev+':'+p]);files.append(dict(path=p,sha256=sha(b)))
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
 # Unused short narrative works; every provider link is audited before reservation.
 candidates=['Vahtikoira','Vanha vaimo','Maantiellä','Onnellinen mies','Kaksi ystävää','Vangit','Muori Sauvage','Korut','Sateenvarjo','Perintö','Kuoleman kynnyksiltä','Hirsalassa','Kylmää verta','Kadonnut kilpa-ajohevonen','Kadonnut sulhanen','Harvinainen mestarinäyte','Jumalien hämäryydessä','Kykenemätön','Kärsivä kukka (1881)','Kuoleva vanki','Köyhä Iivari','Köyhä kalastajan poika','Puujalka soturi','Villi-äiti','Tuska (Maupassant)','Vaari']
 for title in candidates:
  if sum(b['language']=='FI'for b in books)==2:break
  if norm(title)in a['titles']or norm(title)in a['strings']:continue
  try:
   u='https://fi.wikisource.org/wiki/'+urllib.parse.quote(title.replace(' ','_'));p,h=fetch(u,'WS_'+sha(title.encode())[:12]+'.html');aliases=sorted(set(map(int,re.findall(r'gutenberg.org/(?:etext/|ebooks/|files/|cache/epub/)(\d+)',h))));assert not set(aliases)&set(a['numeric']),'RESERVED_PG_ALIAS '+str(aliases)
   other=[html.unescape(v)for v in re.findall(r'href="([^"]+)"',h)if any(z in v for z in ('runeberg.org','gutenberg.org'))];assert all(norm(v)not in a['strings']for v in other),'RESERVED_PROVIDER_URL'
   ps=[html.unescape(re.sub('<[^>]+>','',v)).strip()for v in re.findall(r'<p\b[^>]*>(.*?)</p>',h,re.S)];ps=[v for v in ps if len(v)>160 and len(v.split())>25];assert len(ps)>=8,'TOO_SHORT'
   counts=collections.Counter(re.findall('[a-zåäö]+',' '.join(ps).lower()));assert counts['ja']>=5 and counts['ja']>3*counts['och'],'LANGUAGE'
   bp=G/'books'/('FI'+str(len(books))+'.json');write(bp,ps);books.append(dict(id='WS:fi:'+title.replace(' ','_'),title=title,url=u,language='FI',body=pin(bp),raw=pin(p),PG_aliases=aliases,provider_links=other,paragraphs=len(ps),alias_check='Every PG etext/ebooks/files/cache link and Runeberg URL compared with all committed reservations; title and WS IDs normalized across providers.',genre='narrative short fiction'))
   print('RESERVE_FI',title,aliases,len(ps),flush=True)
  except Exception as e:attempts.append(dict(title=title,error=str(e)));print('skipFI',title,str(e),flush=True)
 assert len(books)==2,'NEED_TWO_FI'
 for bid in range(75572,75640):
  if len(books)==4:break
  if bid in a['numeric']:continue
  try:
   u=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';p,s=fetch(u,f'PG{bid}.txt');lo=re.search(r'\*\*\* START OF .*?\*\*\*',s);hi=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert lo and hi
   head=s[:lo.start()];assert re.search(r'^Language:\s*(.+)',head,re.M)[1].strip()=='English';title=re.search(r'^Title:\s*(.+)',head,re.M)[1].strip();assert norm(title)not in a['titles'];assert not re.search('poem|magazine|journal|history|manual|science|guide|dictionary|report|essays|biograph|papers|how to|craft|vol\\.',title,re.I)
   meta_path,mh=fetch(f'https://www.gutenberg.org/ebooks/{bid}',f'PG{bid}_metadata.html');subjects=[html.unescape(re.sub('<[^>]+>','',v)).strip()for v in re.findall(r'<a[^>]*href="/ebooks/subject/[^>]*>(.*?)</a>',mh,re.S)];assert any(re.search('fiction|stories',v,re.I)for v in subjects),'NOT_NARRATIVE_FICTION'
   ps=[v for v in re.split(r'\n\s*\n',s[lo.end():hi.start()])if len(v)>200 and len(v.split())>35];assert len(ps)>35
   bp=G/'books'/f'PG{bid}.json';write(bp,ps);books.append(dict(id='PG:'+str(bid),title=title,language='EN',url=u,body=pin(bp),raw=pin(p),paragraphs=len(ps),genre='narrative fiction subject preflight',subjects=subjects,metadata=pin(meta_path),alias_check='PG ID plus whole normalized title against all provider reservation metadata.'));print('RESERVE_EN',bid,title,flush=True)
  except Exception as e:attempts.append(dict(id=bid,error=str(e)))
 assert len(books)==4
 dump('SOURCES1258',dict(utc=utc(),books=books,attempts=attempts));dump('RESERVATIONS1258',dict(utc=utc(),before_any_plant=True,books=books,seeds=[1258000000000,1258009999999],audit_revision=a['revision'],metadata=a['files']))
 rev=a['revision'];pins=[]
 for p in ['scripts/kc1152_models.py','scripts/tc2_1165_models.py','scripts/rj1224_models.py','scripts/tk1234_model.py','scripts/tk1234_oracle.py','scripts/tc1245_model.py','scripts/tc1245_sat.py','scripts/sb1250_model.py','scripts/sb1250_exactgen.py','scripts/sb1250_common.py','scripts/sb1250_stage0.py','scripts/sb1250_audit.py','scripts/sf1253_model.py','scripts/sf1253_engine.cpp','scripts/sf1253_run.py','scripts/sf1253_campaign.py','scripts/sf1253_common.py','results/tckey_1234_20261109/ORACLE1234.json','results/tcact_1245_20261110/CONTROLS1245.json','results/coreskel3_1225_20261109/SKELETON1225.json','results/cleanroom_1242_20261110/S3_CONTRACT_REPLAY1242.json']:
  b=subprocess.check_output(['git','show',rev+':'+p]);q=G/'pins'/Path(p).name;q.write_bytes(b);pins.append(dict(commit=rev,original=p,local=pin(q)))
 dump('PINS1258',dict(start=START.isoformat(),deadline=DEADLINE.isoformat(),pins=pins,A27=read(ROOT/'results/tckey_1234_20261109/PINS1234.json')['A27_v3'],source_contract='S3 retained16 windows,109 opening ties,17 mask ties, releases(7,97),(8,95); nine reset lengths sum1027; readers3a; known card names q supplied only at K.',owned=['scripts/sc1258_*','generated/sc1258','results/swapcegar_1258_20261110','notes/BASESOFT_20261110.md','notes/pending/step1258_IDEAS_ROWS.md']))
 clock('stage0_complete')
if __name__=='__main__':main()
