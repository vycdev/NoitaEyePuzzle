"""Preplant novelty, exact pins and cross-provider source reservations."""
from nm1260_common import *
import html,urllib.request,urllib.parse,unicodedata
# Reuse the reservation-metadata-only auditor, including1254 and1255.
source=(ROOT/'scripts/rx1254_setup.py').read_text().replace(" and '/tcrelax_1254_' not in p",'')
ns=dict(globals());tree=ast.parse(source);exec(compile(ast.Module(body=[x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name in ('norm','audit','fetch')],type_ignores=[]),'reservation_audit','exec'),ns)
norm,audit,fetch=[ns[k] for k in ('norm','audit','fetch')]
def main():
 clock('stage0');a=audit();write(G/'reservation_audit.json',a);books=[];attempts=[]
 for title in ['Köyhä Iivari','Köyhä kalastajan poika','Villi-äiti','Tuska (Maupassant)','Vaari','Kuoleman kynnyksiltä','Kykenemätön','Harvinainen mestarinäyte','Jumalien hämäryydessä','Hirsalassa','Kylmää verta','Hukkunut','Iltaseura','Kaksi ystävystä','Käsi','Maankulkija','Merellä','Tuska','Poika','Myrsky','Sokea','Vanha piika']:
  if len(books)==4:break
  if norm(title) in a['titles'] or norm(title) in a['strings']:continue
  try:
   u='https://fi.wikisource.org/wiki/'+urllib.parse.quote(title.replace(' ','_'));rp,h=fetch(u,'WS_'+sha(title.encode())[:12]+'.html');aliases=sorted(set(map(int,re.findall(r'gutenberg.org/(?:etext/|ebooks/|files/|cache/epub/)(\d+)',h))));assert not set(aliases)&set(a['numeric']),'RESERVED_PG_ALIAS'
   links=sorted(set(html.unescape(v) for v in re.findall(r'href="([^"]+)"',h) if any(z in v for z in ('runeberg.org','gutenberg.org'))));assert all(norm(v) not in a['strings'] for v in links),'RESERVED_PROVIDER_URL'
   ps=[html.unescape(re.sub('<[^>]+>','',v)).strip() for v in re.findall(r'<p\b[^>]*>(.*?)</p>',h,re.S)];ps=[v for v in ps if len(v)>160 and len(v.split())>25];assert len(ps)>=8,'TOO_SHORT'
   c=collections.Counter(re.findall('[a-zåäö]+',' '.join(ps).lower()));assert c['ja']>=5 and c['ja']>3*c['och'],'LANGUAGE'
   bp=G/'books'/('FI'+str(len(books))+'.json');write(bp,ps);books.append(dict(id='WS:fi:'+title.replace(' ','_'),title=title,url=u,language='FI',body=pin(bp),raw=pin(rp),PG_aliases=aliases,provider_links=links,paragraphs=len(ps)));print('RESERVE',books[-1]['id'],flush=True)
  except Exception as e:attempts.append(dict(title=title,error=str(e)));print('SKIP_FI',title,str(e),flush=True)
 assert len(books)==4
 for bid in range(75624,75800):
  if len(books)==8:break
  if bid in a['numeric']:continue
  try:
   u=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';rp,s=fetch(u,f'PG{bid}.txt');lo=re.search(r'\*\*\* START OF .*?\*\*\*',s);hi=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert lo and hi
   head=s[:lo.start()];assert re.search(r'^Language:\s*(.+)',head,re.M)[1].strip()=='English';title=re.search(r'^Title:\s*(.+)',head,re.M)[1].strip();assert norm(title) not in a['titles'] and norm(title) not in a['strings']
   mp,mh=fetch(f'https://www.gutenberg.org/ebooks/{bid}',f'PG{bid}_metadata.html');subjects=[html.unescape(re.sub('<[^>]+>','',x)).strip() for x in re.findall(r'<a[^>]+href="/ebooks/subject/[^>]+>(.*?)</a>',mh,re.S)];assert any(re.search('fiction|stories',x,re.I) for x in subjects),'FICTION_SUBJECT_REQUIRED'
   links=sorted(set(html.unescape(v) for v in re.findall(r'href="([^"]+)"',mh) if any(z in v for z in ('runeberg.org','wikisource.org'))));assert all(norm(v) not in a['strings'] for v in links),'RESERVED_ALIAS'
   ps=[v for v in re.split(r'\n\s*\n',s[lo.end():hi.start()]) if len(v)>200 and len(v.split())>35];assert len(ps)>35
   bp=G/'books'/f'PG{bid}.json';write(bp,ps);books.append(dict(id='PG:'+str(bid),title=title,language='EN',url=u,body=pin(bp),raw=pin(rp),metadata=pin(mp),subjects=subjects,provider_links=links,paragraphs=len(ps)));print('RESERVE',bid,title,flush=True)
  except Exception as e:attempts.append(dict(id=bid,error=str(e)))
 assert len(books)==8
 for lang in ('EN','FI'):
  for i,b in enumerate([v for v in books if v['language']==lang]):b['role']='pilot' if i<2 else 'cohort'
 dump('SOURCES1260',dict(utc=utc(),books=books,attempts=attempts));dump('RESERVATIONS1260',dict(utc=utc(),before_any_plant=True,books=books,seeds=[1260000000000,1260009999999],audit_revision=a['revision'],audit_files=a['files'],scope='Exact IDs, whole normalized titles and linked cross-provider aliases against committed reservations through1259; metadata filename inventory only, no author/collection independence claim.'))
 pins=[]
 for x in read(ROOT/'results/tcwall_1249_20261110/PINS1249.json')['pins']:
  b=subprocess.check_output(['git','show',x['commit']+':'+x['path']]);assert sha(b)==x['sha256']==sha((ROOT/x['path']).read_bytes());pins.append(x)
  if Path(x['path']).name in ('tc1245_common.py','tc1245_model.py','tc1245_sat.py','tc1245_fold.py'):(G/'frozen'/Path(x['path']).name).write_bytes(b)
 for path in ('scripts/rx1254_soft.py','scripts/rx1254_hybrid.py','scripts/rx1254_puzzle.py','scripts/rx1254_replay.py','scripts/tw1249_reproduce.py','scripts/tw1249_campaign.py','results/tcwall_1249_20261110/PROTOCOL1249.json'):
  b=subprocess.check_output(['git','show','2652ff004:'+path]);assert b==(ROOT/path).read_bytes();pins.append(dict(pin(ROOT/path),commit='2652ff004'))
 for x in read(ROOT/'results/tcrelax_1254_20261110/PINS1254.json')['pins']:
  assert sha((ROOT/x['path']).read_bytes())==x['sha256']
  if x not in pins:pins.append(x)

 for path,rev in [('scripts/rd1256_solver.py','9845ec761'),('scripts/rd1256_soft.py','9845ec761'),('scripts/rd1256_puzzle.py','9845ec761')]:
  b=subprocess.check_output(['git','show',rev+':'+path]);assert b==(ROOT/path).read_bytes();pins.append(dict(pin(ROOT/path),commit=rev))
 dump('PINS1260',dict(utc=utc(),pins=pins,fixtures_present=True,old_reproduction_commands=['scripts/tw1249_reproduce.py','scripts/rx1254_replay.py']))
 dump('NOVELTY1260',dict(utc=utc(),before_any_plant=True,new='Names learned jointly with moves. Converter: maximize summed soft-table log probability over legal identity/3cycle/two-disjoint-swap moves; top-r per-letter beam; then moved-row-first retractable1245SAT assumptions with core release; exact nine-body legal replay alone certifies.',not_new='Pinned1254soft tables and1245foldedSAT,1249TC/K0 law,unknown order,source projection,null construction.',plan='Names-unknown k1/4/8 correctness EN/FI; tiny fitted-table end-to-end equals brute force over names and moves; then names-unknown k8/k26 two plants+two controls each. Stop at first0/2. k16 only ifk8 passes/k26fails; k26pass ->4plant2null cohort. All1027letters supplied. Old plan historical: Stage1 correctness and k1/2/4/8 EN/FI; freeze converter before fresh k16 two plants+two shuffled controls; moved-top1 plant>=90%,control<=10%;0/2close,1/2onlyk20;else k20,k26 stop first0/2;highest2/2fresh4+2 cohort;T only ifk26cohort>=3/4 and no legal null.',cap_seconds=600,max_workers=2,owned=['scripts/nm1260*','generated/nm1260','results/tcnames_1260_20261110','notes/TCNAMES_20261110.md','notes/IDEAS.md','notes/pending','data/research-map.json','research-map.html'],no_eye=True))
 ledger=(ROOT/'notes/IDEAS.md').read_text();fold=[]
 for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  b=p.read_bytes();ledger+='\n\n<!-- FOLDED1260 '+str(p.relative_to(ROOT))+' '+sha(b)+' -->\n'+b.decode().replace('(../','(');p.unlink();fold.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(b)))
 summary='We are testing whether card names can be learned jointly with legal moves for practice puzzles.\nThe new converter will use moved cards before asking the exact solver to finish the key.\nTwo English and two Finnish works were reserved before any new practice puzzle was made.\nLarger tests will proceed only when the required smaller tests pass.\nNo readable Eye text has appeared, and this run uses synthetic messages only.'
 (ROOT/'notes/IDEAS.md').write_text('<!-- BEGIN_DAILY_STEP1260 -->\n## Daily summary — November 10, 2026, step 1260\n\n'+summary+'\n<!-- END_DAILY_STEP1260 -->\n\n'+ledger);dump('LEDGER_FOLD1260',dict(at_start=fold))
 (ROOT/'notes/TCNAMES_20261110.md').write_text('# TCNAMES — step1260\n\nStart2026-11-10T15:19:30Z; deadline18:49:30Z. Synthetic only. Stage0 reservations and novelty precede all plants; results pending.\n')
 subprocess.run([PY,'scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True);dump('STAGE0_1260',dict(utc=utc(),elapsed=clock('stage0_complete')));checkpoint('NOVELTY1260 and source reservations before plants',True)
if __name__=='__main__':main()
