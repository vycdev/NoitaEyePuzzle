"""Preplant novelty, exact pins, and public source reservation audit."""
from rx1254_common import *
import html,urllib.request,urllib.parse,unicodedata,ast

def norm(s):return re.sub('[^a-z0-9]+',' ',unicodedata.normalize('NFKD',html.unescape(urllib.parse.unquote(str(s)))).lower().encode('ascii','ignore').decode()).strip()
def audit():
 rev=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();paths=[p for p in subprocess.check_output(['git','ls-tree','-r','--name-only',rev],text=True).splitlines() if re.search(r'(^|_)RESERVATIONS?(?=\d|_|\.|$)',Path(p).name,re.I) and Path(p).suffix in ('.json','.jsonl','.md') and '/tcrelax_1254_' not in p];nums=set();titles=set();strings=set();files=[]
 def visit(x,k=''):
  if isinstance(x,dict):
   for kk,v in x.items():
    if kk not in ('audit','metadata','pins','files'):visit(v,kk)
  elif isinstance(x,list):
   for v in x:visit(v,k)
  elif type(x)==int:nums.add(x)
  elif isinstance(x,str):
   strings.add(norm(x));strings.add(norm(re.sub(r'^WS:(fi:)?','',x)))
   if 'title' in k.lower():titles.add(norm(x))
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
 if not p.exists():p.write_bytes(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 (NoitaEyePuzzle public prose research)'}),timeout=25).read())
 return p,p.read_text(encoding='utf-8-sig')
def main():
 clock('stage0');a=audit();write(G/'reservation_audit.json',a);books=[];attempts=[]
 for title in ['Hirsalassa','Kylmää verta','Kadonnut kilpa-ajohevonen','Kadonnut sulhanen','Harvinainen mestarinäyte','Jumalien hämäryydessä','Kykenemätön','Kärsivä kukka (1881)','Kuoleva vanki','Köyhä Iivari','Köyhä kalastajan poika','Puujalka soturi','Villi-äiti','Tuska (Maupassant)','Vaari','Kuoleman kynnyksiltä']:
  if len(books)==2:break
  if norm(title) in a['titles'] or norm(title) in a['strings']:continue
  try:
   u='https://fi.wikisource.org/wiki/'+urllib.parse.quote(title.replace(' ','_'));p,h=fetch(u,'WS_'+sha(title.encode())[:12]+'.html');aliases=sorted(set(map(int,re.findall(r'gutenberg.org/(?:etext/|ebooks/|files/|cache/epub/)(\d+)',h))));assert not set(aliases)&set(a['numeric']),'RESERVED_PG_ALIAS '+str(aliases)
   other=[html.unescape(v) for v in re.findall(r'href="([^"]+)"',h) if any(z in v for z in ('runeberg.org','gutenberg.org'))];assert all(norm(v) not in a['strings'] for v in other),'RESERVED_PROVIDER_URL'
   ps=[html.unescape(re.sub('<[^>]+>','',v)).strip() for v in re.findall(r'<p\b[^>]*>(.*?)</p>',h,re.S)];ps=[v for v in ps if len(v)>160 and len(v.split())>25];assert len(ps)>=8,'TOO_SHORT'
   c=collections.Counter(re.findall('[a-zåäö]+',' '.join(ps).lower()));assert c['ja']>=5 and c['ja']>3*c['och'],'LANGUAGE'
   bp=G/'books'/('FI'+str(len(books))+'.json');write(bp,ps);books.append(dict(id='WS:fi:'+title.replace(' ','_'),title=title,url=u,language='FI',body=pin(bp),raw=pin(p),PG_aliases=aliases,provider_links=other,paragraphs=len(ps),genre='narrative short fiction'));print('RESERVE_FI',title,aliases,len(ps),flush=True)
  except Exception as e:attempts.append(dict(title=title,error=str(e)));print('skipFI',title,str(e),flush=True)
 assert len(books)==2,'NEED_TWO_FI'
 for bid in range(75500,75700):
  if len(books)==4:break
  if bid in a['numeric']:continue
  try:
   u=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';p,s=fetch(u,f'PG{bid}.txt');lo=re.search(r'\*\*\* START OF .*?\*\*\*',s);hi=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert lo and hi
   head=s[:lo.start()];assert re.search(r'^Language:\s*(.+)',head,re.M)[1].strip()=='English';title=re.search(r'^Title:\s*(.+)',head,re.M)[1].strip();assert norm(title) not in a['titles'] and norm(title) not in a['strings'];assert not re.search(r'poem|magazine|journal|history|manual|science|guide|dictionary|report|essays|biograph|papers|vol\.|life of|travel|memoir|autobiograph|philosophy|sermon|oration',title,re.I)
   ps=[v for v in re.split(r'\n\s*\n',s[lo.end():hi.start()]) if len(v)>200 and len(v.split())>35];assert len(ps)>35
   bp=G/'books'/f'PG{bid}.json';write(bp,ps);books.append(dict(id='PG:'+str(bid),title=title,language='EN',url=u,body=pin(bp),raw=pin(p),paragraphs=len(ps),genre='narrative prose'));print('RESERVE_EN',bid,title,flush=True)
  except Exception as e:attempts.append(dict(id=bid,error=str(e)))
 assert len(books)==4
 dump('SOURCES1254',dict(utc=utc(),books=books,attempts=attempts));dump('RESERVATIONS1254',dict(utc=utc(),before_any_plant=True,books=books,seeds=[1254000000000,1254009999999],audit_revision=a['revision'],audit_files=a['files'],scope='Exact source ID/whole normalized title and every linked PG/Runeberg alias checked across committed reservations; no author or anthology independence claim.'))
 pins=[]
 old=read(ROOT/'results/tcwall_1249_20261110/PINS1249.json')
 for x in old['pins']:
  b=subprocess.check_output(['git','show',x['commit']+':'+x['path']]);assert sha(b)==x['sha256'] and (ROOT/x['path']).read_bytes()==b;pins.append(x)
  if Path(x['path']).name in ('tc1245_common.py','tc1245_model.py','tc1245_sat.py','tc1245_fold.py'):(G/'frozen'/Path(x['path']).name).write_bytes(b)
 # Exact metadata and fixture byte pins; no historical answer files read.
 for p in ['scripts/tw1249_reproduce.py','scripts/tw1249_campaign.py','results/tcwall_1249_20261110/PROTOCOL1249.json','results/tcwall_1249_20261110/INPUTS_old_k8_pilot.json','results/tcwall_1249_20261110/INPUTS_old_k16_pilot.json']:
  pins.append(pin(ROOT/p))
 for k in (8,16):
  for c in read(ROOT/f'results/tcwall_1249_20261110/INPUTS_old_k{k}_pilot.json')['cases']:
   assert pin(ROOT/c['input']['path'])==c['input'];pins.append(c['input'])
 dump('PINS1254',dict(utc=utc(),pins=pins,order=read(ROOT/'results/tcwall_1249_20261110/PROTOCOL1249.json')['unknown_order'],family='Exact1249 component benchmark: U_a(r)=(T_a(r)+1) mod83; T0=id; T_a identity/3cycle/two disjoint swaps; same reader-bank no-double constraint. Soft matrices relax this domain, certifier preserves it.'))
 dump('NOVELTY1254',dict(utc=utc(),no_plants=True,method='All-observation independent-card forward/backward smoothing with doubly stochastic shared move tables, Sinkhorn evidence projection, expected transition counts, damping and temperature; confidence-row decimation as retractable assumptions in unchanged1245 folded SAT; cores remove low-confidence assumptions and exclude that row choice from subsequent soft updates. Every proposal requires original legal-key independent replay.',differences={'1234':'No partial deck-domain or endpoint branching: dense real-valued soft assignment messages and shared expected counts.','1245':'Retains exact folded SAT as a backend only; new global relaxation and assumption/core guidance.','1249':'Uses chronological soft marginals, not exact persistent arrays.','1250':'No common-base synchronization; each unknown letter has its own soft table.','1253':'No shared-base hit-discovery solver and no concurrent scientific inputs.'},prior='Identity-heavy T prior (expected four moved rows/83); this is a surrogate, not an exact posterior or exact Baum-Welch likelihood.',signal_rule='Execute requested k16 top1>=3x shuffled-text control; report also moved-only and identity baselines because raw queried-row accuracy is dominated by ~95% identity rows and a control above1/3 makes the3x criterion unattainable.',stages='Stage1 exact controls first; Stage2 k8/k16 two bilingual plants and paired shuffled-text controls at300s; if ratio fails, fresh paired k16 space-versus-next-order-move supplied ablation2plants/arm at300s and close. Else ladder16/20/26 at600s then frozen4+2cohorts; T only after powered26.',owned=['scripts/rx1254*','generated/rx1254','results/tcrelax_1254_20261110','notes/TCRELAX_20261110.md','notes/IDEAS.md','notes/pending','data/research-map.json','research-map.html'],forbidden_writes=['generated/sf1253','results/swapfind_1253*','generated/cb1252','results/commute_backbone_1252*']))
 ledger=(ROOT/'notes/IDEAS.md').read_text();fold=[]
 for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  b=p.read_bytes();ledger+='\n\n<!-- FOLDED1254 '+str(p.relative_to(ROOT))+' '+sha(b)+' -->\n'+b.decode().replace('(../','(');p.unlink();fold.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(b)))
 summary='We are testing whether approximate card positions can guide the exact practice-puzzle solver.\nThe method shares information from every observation before making tentative move choices.\nWe reserved two English and two Finnish works and preserved the earlier solver and test rules.\nIf the approximation does not beat its shuffled-text control, we will test which supplied move helps the older solver most.\nNo real Eye text will be read or fitted during this synthetic experiment.'
 (ROOT/'notes/IDEAS.md').write_text('<!-- BEGIN_DAILY_STEP1254 -->\n## Daily summary — November 10, 2026, step 1254\n\n'+summary+'\n<!-- END_DAILY_STEP1254 -->\n\n'+ledger);dump('LEDGER_FOLD1254',dict(at_start=fold))
 (ROOT/'notes/TCRELAX_20261110.md').write_text('# TCRELAX — step 1254\n\nStart2026-11-10T12:23:24Z; deadline16:23:24Z, charged UTC elapsed on nonsleeping Mac. Synthetic only; Stage0 complete, experimental results pending. Novelty and source reservations precede plants.\n')
 subprocess.run([PY,'scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True);dump('STAGE0_1254',dict(utc=utc(),elapsed=clock('stage0_complete')));checkpoint('NOVELTY1254 and reservations before plants',True)
if __name__=='__main__':main()
