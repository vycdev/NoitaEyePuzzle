"""Exact committed reservations and cross-provider narrative source preflight."""
from wf1261_common import *
import html, urllib.request, urllib.parse, unicodedata
def norm(s):return re.sub('[^a-z0-9]+',' ',unicodedata.normalize('NFKD',html.unescape(urllib.parse.unquote(str(s)))).lower().encode('ascii','ignore').decode()).strip()
def audit():
 rev=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip();paths=[p for p in subprocess.check_output(['git','ls-tree','-r','--name-only',rev],text=True).splitlines()if re.search(r'(^|_)(?:RESERVATIONS?|SOURCES?)(?=\d|_|\.|$)',Path(p).name,re.I)and Path(p).suffix in ('.json','.jsonl','.md')];nums=set();titles=set();strings=set();files=[]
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
 clock('stage0_setup');subprocess.run(['git','-c','pack.threads=1','fetch','origin','main'],check=True);a=audit();write(G/'audit.json',a);books=[];attempts=[]
 # Unused short narrative works; every provider link is audited before reservation.
 candidates=['Käsi (Maupassant)','Merellä (Maupassant)','Maankulkija','Isä','Sota']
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
 for bid in range(75800,75940):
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
 dump('SOURCES1261',dict(utc=utc(),books=books,attempts=attempts));dump('RESERVATIONS1261',dict(utc=utc(),before_any_plant=True,books=books,seeds=[1261000000000,1261009999999],audit_revision=a['revision'],metadata=a['files']))

 pins=[]
 original=['scripts/rd1256_'+v+'.py' for v in ('common','soft','solver','puzzle','replay','controls','campaign')]+['scripts/rx1254_soft.py','scripts/tc1245_model.py','scripts/tc1245_sat.py','scripts/tc1245_fold.py','scripts/tw1249_reproduce.py','scripts/tw1249_campaign.py','scripts/tc2_1165_models.py','scripts/kc1152_models.py','scripts/rj1224_models.py']
 for path in original:
  b=subprocess.check_output(['git','show','ccc8810b5:'+path]);dest=G/'frozen'/Path(path).name;dest.write_bytes(b);pins.append(dict(commit='ccc8810b5',original=path,sha256=sha(b),bytes=len(b),local=pin(dest)))
 dump('PINS1261',dict(utc=utc(),pins=pins,encoder='1249 uses pinned1245 physical/pull definitions',start=START.isoformat(),deadline=DEADLINE.isoformat(),input_allowlist=original+['committed reservation metadata','results/tcround_1256_20261110/INPUTS_pilot26.json','/Users/vycdev/code/NoitaEyePuzzle/generated/rd1256/inputs/pilot26_plant0_EN.json','/Users/vycdev/code/NoitaEyePuzzle/generated/rd1256/outputs/pilot26_plant0_EN.json.marginals.npy'],owned=['scripts/wf1261_*','generated/wf1261','results/tcwidefix_1261_20261110','notes/TCWIDEFIX_20261110.md','notes/pending/step1261_IDEAS_ROWS.md']))
 baseline=[]
 for part in ('common','soft','solver','puzzle','model','fold','sat','controls','campaign'):
  path='scripts/wd1259_'+part+'.py';b=subprocess.check_output(['git','show','7890246f2:'+path]);dest=G/'frozen'/Path(path).name;dest.write_bytes(b);baseline.append(dict(commit='7890246f2',original=path,sha256=sha(b),bytes=len(b),local=pin(dest)))
 dump('BASELINE_PINS1261',dict(utc=utc(),baseline=baseline,encoder_certifier_pins=read(ROOT/'results/tcwide_1259_20261110/PINS1259.json')['pins'],scope='Task-owned copies of1259; original1249 encoder and1259 exact support-s certifier pinned.'))
 dump('NOVELTY1261',dict(utc=utc(),before_any_plant=True,family='W(s): emit, cyclic advance, independent uniform support-s derangement; T0=id; inherited reader exclusions.',method='Diagnose frozen1259 with true supports, onehot tables to converter and4 seeded restarts on both graded s6 inputs; write diagnosis then select exactly one width-aware soft-pass fix. Keep converter unless diagnosis points there. No shared-base model or hidden-name work.',success='Both plants exact full-message legal replay; aggregate queried moved-row top1>=90% plants and<=10% shuffles.',plan='Checks:10full known-key replays,tiny exact sets,fitted small s6/s8,old s4 recovery,2faults; stop on failed check. Freeze before fresh plants; ladder5,6,8,then12,16if8passes; stop firstfailure. Largestpassing>=6fresh4plant2nullcohort.',cap=600,threads_per_worker=1,workers=2,seeds=[1261000000000,1261009999999],no_eye=True,source_audit_through=1260,owned=['scripts/wf1261_*','generated/wf1261','results/tcwidefix_1261_20261110','notes/TCWIDEFIX_20261110.md','notes/pending/step1261_IDEAS_ROWS.md']))
 (ROOT/'notes/TCWIDEFIX_20261110.md').write_text('# TCWIDE — step 1261\n\nStart 2026-11-10T15:42:31Z; deadline 19:12:31Z. Stage 0 reservations and pins precede all plants. Synthetic puzzles only; results pending.\n')
 dump('STAGE0_1261',dict(utc=utc(),elapsed=clock('stage0_complete')));checkpoint('NOVELTY1261 and eight source reservations before plants')
if __name__=='__main__':main()
