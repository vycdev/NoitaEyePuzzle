"""Exact-token book reservations, pin receipts, and lane-one ledger duty."""
from tc1245_common import *
import html,unicodedata,urllib.request,urllib.parse
def norm(s):return re.sub('[^a-z0-9]+',' ',unicodedata.normalize('NFKD',html.unescape(urllib.parse.unquote(s)).lower()).encode('ascii','ignore').decode()).strip()
def audit():
 rev=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();paths=[p for p in subprocess.check_output(['git','ls-tree','-r','--name-only',rev],text=True).splitlines() if re.search(r'(^|_)RESERVATIONS?(?=\d|_|\.|$)',Path(p).name,re.I) and Path(p).suffix in ('.json','.jsonl','.md') and '/tcact_1245_' not in p];nums=set();titles=set();strings=set();meta=[]
 def visit(x,k=''):
  if isinstance(x,dict):
   for k,v in x.items():
    if k in ('metadata','audit','pins','files'):continue
    visit(v,k)
  elif isinstance(x,list):
   for v in x:visit(v,k)
  elif type(x)==int:nums.add(x)
  elif isinstance(x,str):
   strings.update((x,urllib.parse.unquote(x)))
   if 'title' in k.lower():titles.add(norm(x))
   nums.update(int(v) for v in re.findall(r'(?<![\w])(?:PG[:_ -]?)?(\d+)(?![\w])',x,re.I))
   nums.update(int(v) for v in re.findall(r'(?:/ebooks/|/epub/|PG)(\d+)',x))
 for p in paths:
  b=subprocess.check_output(['git','show',rev+':'+p]);meta.append(dict(path=p,sha256=sha(b),bytes=len(b)))
  if p.endswith('.json'):visit(json.loads(b))
  elif p.endswith('.jsonl'):
   for s in b.decode().splitlines():visit(json.loads(s))
  else:visit(b.decode())
 return dict(revision=rev,files=meta,numeric=sorted(nums),titles=sorted(titles),strings=sorted(strings))
def fetch(url,name):
 clock('fetch_'+name);p=G/'books'/name
 if not p.exists():p.write_bytes(urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'NoitaEyePuzzle/1245 public-domain prose research'}),timeout=25).read())
 return p,p.read_bytes()
def main():
 clock('stage0');a=audit();write(G/'reservation_audit.json',a);nums=set(a['numeric']);titles=set(a['titles']);strings=set(a['strings']);books=[];attempts=[]
 # Complete narrative works, not regulatory or scientific prose.
 for title in ['Papin tytär','Agnes','Lain mukaan','Hildred','Salik Sardar Khaanin puoliso','Kamtshatkalaisen vaimo']:
  bid='WS:fi:'+title.replace(' ','_')
  if norm(title) in titles or bid in strings:continue
  try:
   url='https://fi.wikisource.org/w/api.php?'+urllib.parse.urlencode(dict(action='parse',page=title,prop='text',format='json',formatversion=2));rp,raw=fetch(url,'WS_'+title.replace(' ','_')+'.json');d=json.loads(raw);h=d['parse']['text'];ps=[html.unescape(re.sub('<[^>]+>','',v)) for v in re.findall(r'<p\b[^>]*>(.*?)</p>',h,re.S)];ps=[v for v in ps if len(v)>180 and len(v.split())>25]
   if sum(map(len,ps))<12000:
    links=[urllib.parse.unquote(v).replace('_',' ') for v in re.findall(r'href="/wiki/([^"#]+)"',h)];links=list(dict.fromkeys(v for v in links if v.startswith(title+':') or v.startswith(title+'/')))
    for j,ch in enumerate(links[:4]):
     assert norm(ch) not in titles and 'WS:fi:'+ch.replace(' ','_') not in strings,'RESERVED_CHAPTER'
     cp,cb=fetch('https://fi.wikisource.org/w/api.php?'+urllib.parse.urlencode(dict(action='parse',page=ch,prop='text',format='json',formatversion=2)),'WS_'+title.replace(' ','_')+'_chapter'+str(j)+'.json');hh=json.loads(cb)['parse']['text'];ps += [html.unescape(re.sub('<[^>]+>','',v)) for v in re.findall(r'<p\b[^>]*>(.*?)</p>',hh,re.S) if len(re.sub('<[^>]+>','',v))>180]
   aliases=[int(v) for v in re.findall(r'gutenberg.org/(?:etext|ebooks)/(\d+)',h)]
   body='\n\n'.join(ps);c=collections.Counter(re.findall('[a-zåäö]+',body.lower()));assert len(body)>2200 and c['ja']>4*(c['och']+1) and c['että']>0
   bp=G/'books'/('FI'+str(len(books))+'.body.txt');bp.write_text(body);books.append(dict(book=bid,title=title,url='https://fi.wikisource.org/wiki/'+urllib.parse.quote(title.replace(' ','_')),language='FI',role='development' if len(books)<2 else 'gate',body=pin(bp),raw=pin(rp),paragraphs=len(ps),language_counts={k:c[k] for k in ('ja','että','hän','oli','och','att')},genre='narrative prose',PG_collection_aliases=aliases,PG_aliases_in_broad_reserved_catalog=sorted(set(aliases)&nums),freshness_scope='Exact Wikisource work ID and whole normalized title; no claim of disjointness from the previously catalog-reserved Finnish Gutenberg collection.'));print('FI',title,len(body),flush=True)
   if len(books)==4:break
  except Exception as e:attempts.append(dict(book=bid,error=repr(e)));print('skip',title,repr(e),flush=True)
 for bid in [78782,76525,77849,78863,72734,73769,72874]+list(range(75040,75200))+list(range(75200,75900)):
  if bid in nums:continue
  try:
   url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';rp,raw=fetch(url,f'PG{bid}.txt');s=raw.decode('utf-8-sig');lo=re.search(r'\*\*\* START OF .*?\*\*\*',s);hi=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert lo and hi;header=s[:lo.start()];language=re.search(r'^Language:\s*(.+)',header,re.M)[1].strip();assert language in ('English','Finnish');lang='EN' if language=='English' else 'FI';assert sum(b['language']==lang for b in books)<4;title=re.search(r'^Title:\s*(.+)',header,re.M)[1].strip();assert norm(title) not in titles
   # Reject obvious nonnarrative titles, then retain prose paragraphs.
   assert not re.search('biograph|history|wonders|poem|poetry|journal|magazine|science|guide|dictionary|handbook|report|essays|manual|philosophy',title,re.I)
   body=s[lo.end():hi.start()];ps=[p for p in re.split(r'\n\s*\n',body) if len(p)>180 and len(p.split())>30];assert len(ps)>40
   bp=G/'books'/f'PG{bid}.body.txt';bp.write_text('\n\n'.join(ps));books.append(dict(book=bid,title=title,url=url,language=lang,role='development' if sum(b['language']==lang for b in books)<2 else 'gate',body=pin(bp),raw=pin(rp),paragraphs=len(ps),genre='narrative prose, paragraph preflight'));print(lang,bid,title,flush=True)
   if len(books)==8:break
  except Exception as e:attempts.append(dict(book=bid,error=repr(e)))
 assert len(books)==8
 dump('SOURCES1245',dict(utc=utc(),books=books,attempts=attempts))
 dump('RESERVATIONS1245',dict(utc=utc(),books=books,seeds={k:[1245000000000+i*1000000,1245000000000+(i+1)*1000000-1] for i,k in enumerate(('controls','pilot','ladder','null','gate','tail'))},audit=pin(G/'reservation_audit.json'),metadata=a['files'],no_plants=True,scope='Exact-token IDs and whole normalized titles in committed reservation files through 1244; metadata/preservation aliases excluded.'))
 pins=[]
 groups=[('HEAD',['scripts/tk1234_native.cpp','scripts/tk1234_support.inc','scripts/tk1234_oracle.py','results/tckey_1234_20261109/ORACLE1234.json','results/tckey_1234_20261109/NATIVE_ORACLE_parameters_1234.json','results/tckey_1234_20261109/FULL_CONTROLS1234.json']),('33bfa483d',['scripts/tk1231_closure.py','scripts/tk1231_completion.py','results/tknear2_1231_20261109/DECODE_PILOT_FREEZE1231.json']),('dbb58bf22',['scripts/rj1224_law.py','scripts/rj1224_models.py']),('02816852c',['results/coreskel3_1225_20261109/SKELETON1225.json']),('da1238fcf',['results/cleanroom_1242_20261110/SKELETON_DIFF1242.json','results/cleanroom_1242_20261110/SKELETON_CENSUS1242.json']),('55d68d544',['results/s3cont_1230_20261109/PINS1230.json'])]
 for rev,paths in groups:
  for p in paths:
   b=subprocess.check_output(['git','show',rev+':'+p]);pins.append(dict(commit=rev,path=p,sha256=sha(b),bytes=len(b),current_equal=(ROOT/p).exists() and (ROOT/p).read_bytes()==b))
 old=read(ROOT/'results/tckey_1234_20261109/PINS1234.json')
 for p in old['A27_v3']:assert pin(ROOT/p['path'])==p
 dump('PINS1245',dict(utc=utc(),start=START.isoformat(),deadline=DEADLINE.isoformat(),pins=pins,A27_v3=old['A27_v3'],Eye_parent_metadata=old['Eye_metadata_only'],parents_metadata=old['parents_metadata_only']))
 ledger=(ROOT/'notes/IDEAS.md').read_text();fold=[]
 for p in subprocess.check_output(['git','ls-files','notes/pending/*_IDEAS_ROWS.md'],text=True).splitlines():
  b=(ROOT/p).read_bytes();ledger+='\n\n<!-- FOLDED1245 '+p+' '+sha(b)+' -->\n'+b.decode().replace('(../','(');(ROOT/p).unlink();fold.append(p)
 summary='We are testing a different way to recover the card puzzle actions from practice text.\nWe reserved new English and Finnish stories and separate books for a later recovery check.\nThe independent repeated-passage selection is being checked alongside the earlier selection.\nEvery proposed key must reproduce all nine practice messages exactly.\nNo readable Eye text has appeared, and real-message fitting remains gated.'
 ledger='<!-- BEGIN_DAILY_STEP1245 -->\n## Daily summary — November 10, 2026, step 1245\n\n'+summary+'\n<!-- END_DAILY_STEP1245 -->\n\n'+ledger;(ROOT/'notes/IDEAS.md').write_text(ledger);dump('LEDGER_FOLD1245',dict(paths=fold))
 d=read(ROOT/'data/research-map.json');node=next(n for n in d['nodes'] if n['id']=='coreskel3-1225-s3');node['evidence'].append(dict(label='Independent discovery selection differs; S3 contract replay exact',path='notes/CLEANROOM_20261110.md'));node['next']='Test the unknown per-letter TC/K0 actions with independent source-skeleton sensitivity; 1242 discovery has404ties versus378inS3.';write(ROOT/'data/research-map.json',d)
 (ROOT/'notes/TCACT_20261110.md').write_text('# TCACT — step 1245, lane 1\n\nStart2026-11-10T07:33:05Z; four-hour charged-awake deadline11:33:05Z; research stop11:08:05Z. At most two single-thread workers, no long-job submission, new bulk stops below8GiB. All task bulk/temp/cache stay under ignored generated/tc1245. Stage0 reserves fresh narrative books before plants. No fitted Eye call.\n')
 subprocess.run([PY,'scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True);dump('STAGE0_1245',dict(utc=utc(),elapsed=clock('stage0_done')));checkpoint('Stage0 pins reservations and ledger',True)
if __name__=='__main__':main()
