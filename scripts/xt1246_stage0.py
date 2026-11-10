"""Pin requested puzzle implementations and reserve eight fresh prose books."""
from xt1246_common import *
import html, urllib.request, urllib.parse
def fetch(url,name):
 p=G/'books'/name
 if not p.exists():
  time.sleep(2)
  if 'fi.wikisource.org/w/api.php?'in url:
   title=urllib.parse.parse_qs(urllib.parse.urlparse(url).query)['page'][0];u='https://fi.wikisource.org/wiki/'+urllib.parse.quote(title.replace(' ','_'))
   h=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 (Noita puzzle public prose research)'}),timeout=30).read().decode('utf-8');p.write_text(json.dumps(dict(parse=dict(text=h),fetch_url=u)))
  else:p.write_bytes(urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'NoitaEyePuzzle/1246 public-domain prose research'}),timeout=30).read())
 return p.read_text(encoding='utf-8-sig')
def normalize(s):return re.sub('[^A-Z]+',' ',''.join(c for c in unicodedata.normalize('NFKD',s).upper()if not unicodedata.combining(c))).strip()
def prose(ps,lang):
 words={'EN':{'the','and','was','he','she','it','that','to'},'FI':{'ja','oli','hän','että','se','kun','ei','niin'}}[lang]
 out=[]
 for p in ps:
  p=html.unescape(re.sub('<[^>]+>','',p));tokens=re.findall(r'[a-zåäö]+',p.lower())
  if len(p)>=200 and len(tokens)>=35 and sum(w in words for w in tokens)>=5 and re.search(r'[.!?][”"’\s]*$',p.strip()) and not any(s in p.lower()for s in ('project gutenberg','transcriber','copyright','www.','license','sisällys')):out.append(p)
 return out
def main():
 clock('stage0_start');a=audit();pins=[]
 specs=[('02816852c','results/coreskel3_1225_20261109/SKELETON1225.json'),('da1238fcf','results/cleanroom_1242_20261110/SKELETON_DIFF1242.json'),('da1238fcf','results/cleanroom_1242_20261110/SKELETON_FREEZE1242.json'),('da1238fcf','results/cleanroom_1242_20261110/S3_CONTRACT_REPLAY1242.json'),('da1238fcf','results/cleanroom_1242_20261110/FIXED_MODEL_DATA1242.json'),('55d68d544','results/s3cont_1230_20261109/PINS1230.json')]
 for rev,p in specs:
  q=G/'pins'/Path(p).name;q.write_bytes(git('show',rev+':'+p));pins.append(dict(commit=rev,original=p,local=pin(q)))
 for p in ['scripts/cr1242_model.py','scripts/cr1242_skeleton.py','scripts/cr1242_ties.py','scripts/cr1242_search_clock.cpp','scripts/aj1241_tailfast_solver.cpp','scripts/aj1241_tailfast_runtime.py','scripts/ad1238_model.py','scripts/m111_1233_late_models.py','scripts/m111_1233_bridge_models.py','notes/MARATHON111_20261109.md','notes/ACTDEC_20261109.md','notes/ACTJOB_20261110.md','results/marathon111_1233_20261109/A27V3_1233.json','results/cleanroom_1242_20261110/PINS1242.json']:
  pins.append(pin(ROOT/p))
 assert load(ROOT/'results/marathon111_1233_20261109/A27V3_1233.json')['rule_sha256']=='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69'
 dump('PINS1246',dict(utc=utc(),start_utc=START.isoformat(),deadline_utc=(START+datetime.timedelta(hours=4)).isoformat(),pins=pins,A27_rule_sha256='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69',origin=a['origin'],owned_paths=['scripts/xt1246_*','generated/xt1246','results/extraties_1246_20261110','notes/EXTRATIES_20261110.md','notes/pending/step1246_IDEAS_ROWS.md'],input_scope='Committed named model/tie metadata; exact known-key packets listed in PINS1242; fresh public prose. Eye ciphertext only Stage2 exact necessary roots and gated Stage4. No1244/1245scientific receipts/longjobs/private/scratch inputs.'))
 if __name__=='__main__' and len(__import__('sys').argv)>1 and __import__('sys').argv[1]=='audit':
  print('WS RESERVED',sorted(a['wikisource_ids']));print('FREE PG',[n for n in range(75100,75200)if n not in a['numeric']][:35]);return
 books=[];attempts=[]
 fi=['Puukkojunkkarit','Murtavia voimia','Isänmaa','Lehtori Hellmanin vaimo','Lapsenpiika','Hovineuvos','Rikas enoni','Rautakanki','Köyhä poika','Jouluaatto','Teerelän perhe','Eeva','Maaemon lapsia','Veljekset',"Veneh'ojalaiset",'Greta ja hänen Herransa','Pakolaiset','Laulu tulipunaisesta kukasta','Ennen päivän nousua','Elämän meri','Tulitikkuja lainaamassa']
 for title in fi:
  if sum(b['language']=='FI'for b in books)==4:break
  if norm(title)in a['wikisource_ids']or norm(title)in a['titles']:continue
  try:
   url='https://fi.wikisource.org/w/api.php?'+urllib.parse.urlencode(dict(action='parse',page=title,prop='text',format='json',formatversion=2));stem='WS_'+hashlib.sha256(title.encode()).hexdigest()[:12];data=json.loads(fetch(url,stem+'.json'));assert 'parse'in data,data.get('error')
   h=data['parse']['text'];ps=prose(re.findall(r'<p\b[^>]*>(.*?)</p>',h,re.S),'FI');chapters=[]
   if len(ps)<8:
    for href in dict.fromkeys(re.findall(r'href="([^"]+)"',h)):
     parsed=urllib.parse.urlparse(urllib.parse.urljoin('https://fi.wikisource.org',html.unescape(href)));sub=urllib.parse.unquote(parsed.path.removeprefix('/wiki/')).replace('_',' ')
     if parsed.netloc!='fi.wikisource.org'or not parsed.path.startswith('/wiki/')or not sub.startswith((title+':',title+'/'))or parsed.fragment:continue
     assert norm(sub)not in a['wikisource_ids']and norm(sub)not in a['titles'],'reservedchapter'
     su='https://fi.wikisource.org/w/api.php?'+urllib.parse.urlencode(dict(action='parse',page=sub,prop='text',format='json',formatversion=2));sh=json.loads(fetch(su,stem+'_'+hashlib.sha256(sub.encode()).hexdigest()[:8]+'.json'));ps+=prose(re.findall(r'<p\b[^>]*>(.*?)</p>',sh['parse']['text'],re.S),'FI');chapters.append(sub)
     if len(ps)>=30:break
   assert len(ps)>=8,'too few prose paragraphs'
   counts={w:sum(len(re.findall(r'\b'+w+r'\b',p.lower()))for p in ps)for w in ('ja','oli','hän','että','och','det')};assert counts['ja']>=5 and counts['ja']>3*counts['och']
   b=dict(id='WS:'+title,title=title,language='FI',url='https://fi.wikisource.org/wiki/'+urllib.parse.quote(title.replace(' ','_')),chapters=chapters,fi_counts=counts,paragraphs=[normalize(p)for p in ps],preview=ps[0][:350]);q=G/'books'/(stem+'_paragraphs.json');q.write_text(json.dumps(b,ensure_ascii=False));books.append({k:v for k,v in b.items()if k!='paragraphs'}|dict(path=str(q.relative_to(ROOT)),sha256=pin(q)['sha256'],paragraph_count=len(ps)));print('SOURCE',title,len(ps),counts,flush=True)
  except Exception as e:attempts.append(dict(id='WS:'+title,error=str(e)));print('skipFI',title,str(e)[:100],flush=True)
 assert len(books)==4,attempts
 for n in range(75100,75300):
  if len(books)==8:break
  if n in a['numeric']:continue
  try:
   url=f'https://www.gutenberg.org/cache/epub/{n}/pg{n}.txt';s=fetch(url,f'PG{n}.txt');m=re.search(r'\*\*\* START OF .*?\*\*\*',s);end=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert m and end
   header=s[:m.start()];assert re.search(r'^Language:\s*(.+)',header,re.M)[1].strip()=='English';title=re.search(r'^Title:\s*(.+)',header,re.M)[1].strip();assert norm(title)not in a['titles'];assert not any(w in title.lower()for w in ('poem','verse','lyrics','catalogue','recipes','dictionary','handbook','manual','guide','vol.','volume'))
   ps=prose(re.split(r'\n\s*\n',s[m.end():end.start()]),'EN');assert len(ps)>=20
   b=dict(id='PG:'+str(n),title=title,language='EN',url=url,paragraphs=[normalize(p)for p in ps],preview=ps[5][:350]);q=G/'books'/f'PG{n}_paragraphs.json';q.write_text(json.dumps(b));books.append({k:v for k,v in b.items()if k!='paragraphs'}|dict(path=str(q.relative_to(ROOT)),sha256=pin(q)['sha256'],paragraph_count=len(ps)));print('SOURCE',n,title,len(ps),flush=True)
  except Exception as e:attempts.append(dict(id='PG:'+str(n),error=str(e)));print('skipEN',n,str(e)[:80],flush=True)
 assert len(books)==8
 for lang in ('EN','FI'):
  for i,b in enumerate(b for b in books if b['language']==lang):b['role']='development'if i<2 else'held_back_gate'
 dump('SOURCES1246',dict(utc=utc(),sources=books,attempts=attempts,normalization='NFKD accent-fold A-Z SPACE; paragraph prose/function-word and punctuation filter; source-class/neutral edits declared separately.'))
 dump('RESERVATIONS1246',dict(utc=utc(),before_any_plant=True,sources=books,seeds=[1246000000000,1246009999999],audit_origin=a['origin'],heldback_reaudit_required=True))
 clock('stage0_complete',books=8);checkpoint('EXTRATIES1246 stage0 pins and fresh prose reservations before plants')
if __name__=='__main__':main()
