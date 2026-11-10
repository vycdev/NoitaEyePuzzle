"""Cross-provider source audit and prospective replacement reservations."""
from xt1246_common import *
import urllib.request, urllib.parse, html
from xt1246_stage0 import prose,normalize
def audit_original():
 a=load(G/'reservation_union.json');rows=[]
 for b in load(R/'SOURCES1246.json')['sources']:
  if b['language']!='FI':continue
  p=G/'books'/('WS_'+hashlib.sha256(b['title'].encode()).hexdigest()[:12]+'.json');h=load(p)['parse']['text'];ids=sorted({int(v)for v in re.findall(r'gutenberg.org/(?:etext/|ebooks/|files/|cache/epub/)(\d+)',h)});rows.append(dict(id=b['id'],aliases=['PG:'+str(n)for n in ids],reserved_aliases=[n for n in ids if n in a['numeric']],raw=pin(p)))
 dump('SOURCE_CORRECTION1246',dict(utc=utc(),rows=rows,qualification='All four originalFIworks collide via old/etext/PGaliases. Original source reservations/plantinputs/engines/outputs stay immutable. Original cohorts are conditionaldevelopmentdiagnostics only, not freshbookreplication or gatecredit. Exact U conflict and knownkeyengineeringcontrols do not depend on source freshness. Prospective replacement requires fresh reservations/unchangedlaw/onechangedecoder/newseeds, and an independently sealed cohort. No heldbackplant was generated.',cause='Initial WS/title audit omitted PG/etext/ aliases on WSsourcepages. The existing numeric union already contained these IDs; identity normalization, not token lookup, failed.',originals=pin(R/'SOURCES1246.json'),evidence=pin(G/'crossref_token_matches.txt')))
def fetch(title):
 p=G/'books'/('fix_'+hashlib.sha256(title.encode()).hexdigest()[:16]+'.html')
 if not p.exists():
  time.sleep(3);u='https://fi.wikisource.org/wiki/'+urllib.parse.quote(title.replace(' ','_'));p.write_bytes(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 (Noita public prose source audit)'}),timeout=25).read())
 return p,p.read_text()
def reserve():
 clock('source_replacement_reservation_start');subprocess.run(['git','fetch','origin','main'],check=True);a=audit();books=[];attempts=[]
 candidates=['Luonnonkirja','Yksinkertainen sydän','Automaatteja','Bagdadin rahankauppias','Hildred','Elämän kasvojen edessä','Käyntini Tapiolassa, Ahtolassa, Tuonelassa ja Yläilmoissa','Arabialainen yö','Kauppias Roller','Kuoleman kynnyksiltä','Merellä (Maupassant)','Heikot sielut','Erinomainen mies','Hienoa sukua','Hirsalassa','Kylmää verta','Kadonnut kilpa-ajohevonen','Kadonnut sulhanen','Harvinainen mestarinäyte','Jumalien hämäryydessä','Kykenemätön','Kärsivä kukka (1881)','Kuoleva vanki','Köyhä Iivari','Köyhä kalastajan poika']
 for title in candidates:
  if len(books)==4:break
  if norm(title)in a['titles']or norm(title)in a['wikisource_ids']:continue
  try:
   p,h=fetch(title);aliases=sorted({int(v)for v in re.findall(r'gutenberg.org/(?:etext/|ebooks/|files/|cache/epub/)(\d+)',h)});assert not set(aliases)&set(a['numeric']),'reserved PGalias '+str(set(aliases)&set(a['numeric']))
   assert not re.search(r'(Näytelmä|näytelmä|runoelma|näytös|Näytös)',re.sub('<[^>]+>','',h)[0:50000]),'play/verse-drama indicators'
   ps=prose(re.findall(r'<p\b[^>]*>(.*?)</p>',h,re.S),'FI');chapters=[];raws=[pin(p)]
   if len(ps)<8:
    for href in dict.fromkeys(re.findall(r'href="([^"]+)"',h)):
     u=urllib.parse.urlparse(urllib.parse.urljoin('https://fi.wikisource.org',html.unescape(href)));sub=urllib.parse.unquote(u.path.removeprefix('/wiki/')).replace('_',' ')
     if u.netloc!='fi.wikisource.org'or not sub.startswith((title+':',title+'/'))or u.fragment:continue
     assert norm(sub)not in a['titles']and norm(sub)not in a['wikisource_ids'],'reservedchapter'
     sp,sh=fetch(sub);salias={int(v)for v in re.findall(r'gutenberg.org/(?:etext/|ebooks/|files/|cache/epub/)(\d+)',sh)};assert not salias&set(a['numeric']),'reservedchapterPGalias';aliases=sorted(set(aliases)|salias);ps+=prose(re.findall(r'<p\b[^>]*>(.*?)</p>',sh,re.S),'FI');chapters.append(sub);raws.append(pin(sp))
     if len(ps)>=30:break
   assert len(ps)>=8,'fewer than8proseparagraphs';counts={w:sum(len(re.findall(r'\b'+w+r'\b',s.lower()))for s in ps)for w in ('ja','oli','hän','että','och')};assert counts['ja']>=5 and counts['ja']>3*counts['och']
   b=dict(id='WS:'+title,title=title,language='FI',url='https://fi.wikisource.org/wiki/'+urllib.parse.quote(title.replace(' ','_')),aliases=['PG:'+str(n)for n in aliases],paragraphs=[normalize(s)for s in ps],raws=raws,chapters=chapters,fi_counts=counts,preview=ps[0][:350]);q=G/'books'/('fix_'+hashlib.sha256(title.encode()).hexdigest()[:16]+'_paragraphs.json');q.write_text(json.dumps(b,ensure_ascii=False));books.append({k:v for k,v in b.items()if k!='paragraphs'}|dict(path=str(q.relative_to(ROOT)),sha256=pin(q)['sha256'],paragraph_count=len(ps),role='development'if len(books)<2 else'held_back_gate'));print('FRESH_SOURCE',title,aliases,len(ps),flush=True)
  except Exception as e:attempts.append(dict(title=title,error=str(e)));print('SOURCE_SKIP',title,str(e)[:100],flush=True)
  clock('source_replacement_candidate')
 p=R/'SOURCE_REPLACEMENT_ATTEMPTS1246.json'
 if p.exists()and not(R/'SOURCE_REPLACEMENT_ATTEMPTS_PRELIM1246.json').exists():(R/'SOURCE_REPLACEMENT_ATTEMPTS_PRELIM1246.json').write_bytes(p.read_bytes())
 dump('SOURCE_REPLACEMENT_ATTEMPTS1246',dict(utc=utc(),attempts=attempts,qualified=books,complete=len(books)==4))
 if len(books)!=4:raise RuntimeError('Not enough unreservedpublicFIproseyet; seeexactattempts')
 en=[b for b in load(R/'SOURCES1246.json')['sources']if b['language']=='EN'];dump('SOURCES_REPLACEMENT1246',dict(utc=utc(),sources=en+books,prospective_only=True,original_preserved=True))
 dump('RESERVATIONS_REPLACEMENT1246',dict(utc=utc(),sources=en+books,seeds=[1246008000000,1246008999999],before_any_replacement_plant=True,audit_origin=a['origin'],alias_rule='AllPG/etext/ebooks/files/cacheIDsfromeveryWSparentandusedchaptermustnotappearinthecommittedexactnumericunion; exactWS/titlechecksasbefore.'))
 checkpoint('EXTRATIES1246 reserve prospectively fresh prose after cross-provider correction')
if __name__=='__main__':globals()[__import__('sys').argv[1]]()
