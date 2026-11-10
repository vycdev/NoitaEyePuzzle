"""Exact committed reservations and cross-provider narrative source preflight."""
from wd1259_common import *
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
 candidates=['Mademoiselle Fifi','Neiti Fifi','Rasvapallo','Muuan kaksintaistelu','Pelko','Jouluilta','Rippituoli','Normandialainen juttu','Mylly','Maalaistyttö','Muori Sauvage','Korut','Sateenvarjo','Perintö','Kuoleman kynnyksiltä','Tuska (Maupassant)','Vaari','Köyhä Iivari','Köyhä kalastajan poika','Villi-äiti','Vanha vaimo','Maantiellä','Onnellinen mies','Kaksi ystävää','Vangit','Muori Sauvage','Korut','Sateenvarjo','Perintö','Kuoleman kynnyksiltä','Hirsalassa','Kylmää verta','Kadonnut kilpa-ajohevonen','Kadonnut sulhanen','Harvinainen mestarinäyte','Jumalien hämäryydessä','Kykenemätön','Kärsivä kukka (1881)','Kuoleva vanki','Köyhä Iivari','Köyhä kalastajan poika','Puujalka soturi','Villi-äiti','Tuska (Maupassant)','Vaari']
 for title in candidates:
  if sum(b['language']=='FI'for b in books)==4:break
  if norm(title)in a['titles']or norm(title)in a['strings'] or any(norm(b['title'])==norm(title) for b in books):continue
  try:
   u='https://fi.wikisource.org/wiki/'+urllib.parse.quote(title.replace(' ','_'));p,h=fetch(u,'WS_'+sha(title.encode())[:12]+'.html');aliases=sorted(set(map(int,re.findall(r'gutenberg.org/(?:etext/|ebooks/|files/|cache/epub/)(\d+)',h))));assert not set(aliases)&set(a['numeric']),'RESERVED_PG_ALIAS '+str(aliases)
   other=[html.unescape(v)for v in re.findall(r'href="([^"]+)"',h)if any(z in v for z in ('runeberg.org','gutenberg.org'))];assert all(norm(v)not in a['strings']for v in other),'RESERVED_PROVIDER_URL'
   ps=[html.unescape(re.sub('<[^>]+>','',v)).strip()for v in re.findall(r'<p\b[^>]*>(.*?)</p>',h,re.S)];ps=[v for v in ps if len(v)>160 and len(v.split())>25];assert len(ps)>=6,'TOO_SHORT'
   counts=collections.Counter(re.findall('[a-zåäö]+',' '.join(ps).lower()));assert counts['ja']>=5 and counts['ja']>3*counts['och'],'LANGUAGE'
   bp=G/'books'/('FI'+str(len(books))+'.json');write(bp,ps);books.append(dict(id='WS:fi:'+title.replace(' ','_'),title=title,url=u,language='FI',body=pin(bp),raw=pin(p),PG_aliases=aliases,provider_links=other,paragraphs=len(ps),alias_check='Every PG etext/ebooks/files/cache link and Runeberg URL compared with all committed reservations; title and WS IDs normalized across providers.',genre='narrative short fiction'))
   print('RESERVE_FI',title,aliases,len(ps),flush=True)
  except Exception as e:attempts.append(dict(title=title,error=str(e)));print('skipFI',title,str(e),flush=True)
 assert len(books)==4,'NEED_FOUR_FI'
 for bid in range(75700,75830):
  if len(books)==8:break
  if bid in a['numeric']:continue
  try:
   u=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';p,s=fetch(u,f'PG{bid}.txt');lo=re.search(r'\*\*\* START OF .*?\*\*\*',s);hi=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert lo and hi
   head=s[:lo.start()];assert re.search(r'^Language:\s*(.+)',head,re.M)[1].strip()=='English';title=re.search(r'^Title:\s*(.+)',head,re.M)[1].strip();assert norm(title)not in a['titles'];assert not re.search('poem|magazine|journal|history|manual|science|guide|dictionary|report|essays|biograph|papers|how to|craft|vol\\.',title,re.I)
   meta_path,mh=fetch(f'https://www.gutenberg.org/ebooks/{bid}',f'PG{bid}_metadata.html');subjects=[html.unescape(re.sub('<[^>]+>','',v)).strip()for v in re.findall(r'<a[^>]*href="/ebooks/subject/[^>]*>(.*?)</a>',mh,re.S)];assert any(re.search('fiction|stories',v,re.I)for v in subjects),'NOT_NARRATIVE_FICTION'
   ps=[v for v in re.split(r'\n\s*\n',s[lo.end():hi.start()])if len(v)>200 and len(v.split())>35];assert len(ps)>35
   bp=G/'books'/f'PG{bid}.json';write(bp,ps);books.append(dict(id='PG:'+str(bid),title=title,language='EN',url=u,body=pin(bp),raw=pin(p),paragraphs=len(ps),genre='narrative fiction subject preflight',subjects=subjects,metadata=pin(meta_path),alias_check='PG ID plus whole normalized title against all provider reservation metadata.'));print('RESERVE_EN',bid,title,flush=True)
  except Exception as e:attempts.append(dict(id=bid,error=str(e)))
 assert len(books)==8 and len({norm(b['title']) for b in books})==8
 for lang in ('EN','FI'):
  for i,b in enumerate(v for v in books if v['language']==lang):b['role']='pilot' if i<2 else 'cohort'
 dump('SOURCES1259',dict(utc=utc(),books=books,attempts=attempts));dump('RESERVATIONS1259',dict(utc=utc(),before_any_plant=True,books=books,seeds=[1259000000000,1259009999999],audit_revision=a['revision'],metadata=a['files']))

 pins=[]
 original=['scripts/rd1256_'+v+'.py' for v in ('common','soft','solver','puzzle','replay','controls','campaign')]+['scripts/rx1254_soft.py','scripts/tc1245_model.py','scripts/tc1245_sat.py','scripts/tc1245_fold.py','scripts/tw1249_reproduce.py','scripts/tw1249_campaign.py','scripts/tc2_1165_models.py','scripts/kc1152_models.py','scripts/rj1224_models.py']
 for path in original:
  b=subprocess.check_output(['git','show','ccc8810b5:'+path]);dest=G/'frozen'/Path(path).name;dest.write_bytes(b);pins.append(dict(commit='ccc8810b5',original=path,sha256=sha(b),bytes=len(b),local=pin(dest)))
 dump('PINS1259',dict(utc=utc(),pins=pins,encoder='1249 uses pinned1245 physical/pull definitions',start=START.isoformat(),deadline=DEADLINE.isoformat(),input_allowlist=original+['committed reservation metadata','results/tcround_1256_20261110/INPUTS_pilot26.json','/Users/vycdev/code/NoitaEyePuzzle/generated/rd1256/inputs/pilot26_plant0_EN.json','/Users/vycdev/code/NoitaEyePuzzle/generated/rd1256/outputs/pilot26_plant0_EN.json.marginals.npy'],owned=['scripts/wd1259_*','generated/wd1259','results/tcwide_1259_20261110','notes/TCWIDE_20261110.md','notes/pending/step1259_IDEAS_ROWS.md']))
 dump('NOVELTY1259',dict(utc=utc(),before_any_plant=True,family='W(s): emit, cyclic advance, then uniform derangement of uniform s-subset; T0=id; inherited no-double reader exclusions condition the sampled moves. Other identity letters explicitly supplied only.',method='Pinned1256 soft pass, width prior s; selected offdiagonal-mass row subset, restricted Hungarian plus Murty top8, beam64; inherited exact SAT with generalized exact support s and sound matching fold, moved-row retractable assumptions only.',different_from1258='Independent per-letter moves; no shared base; required fitted-table end-to-end controls at s4 and s8.',success='Both plants exact full-message legal replay; aggregate planted-path queried moved-row top1>=90% and shuffle<=10%.',plan='s4,8,16; if16passes24,32; if8passes16fails12; highestpassing>=8fresh4+2cohort; stop on correctness failure.',cap=600,threads=1,workers=1,seeds=[1259000000000,1259009999999],no_eye=True))
 (ROOT/'notes/TCWIDE_20261110.md').write_text('# TCWIDE — step 1259\n\nStart 2026-11-10T14:21:10Z; deadline 17:51:10Z. Stage 0 reservations and pins precede all plants. Synthetic puzzles only; results pending.\n')
 dump('STAGE0_1259',dict(utc=utc(),elapsed=clock('stage0_complete')));checkpoint('NOVELTY1259 and eight source reservations before plants')
if __name__=='__main__':main()
