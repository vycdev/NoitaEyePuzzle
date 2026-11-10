from tw1249_common import *
import urllib.request,urllib.parse,html,unicodedata
def norm(s):return re.sub('[^a-z0-9]+',' ',unicodedata.normalize('NFKD',html.unescape(urllib.parse.unquote(s)).lower()).encode('ascii','ignore').decode()).strip()
def fetch(url,name):
 p=G/'books'/name
 if not p.exists():p.write_bytes(urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'NoitaEyePuzzle/1249 public narrative source preflight'}),timeout=25).read())
 return p,p.read_bytes()
def main():
 clock('stage0_setup');a=read(G/'reservation_audit.json');nums=set(a['numeric']);titles=set(a['titles']);strings=set(a['strings']);books=[];attempts=[]
 for title in ['Ompelija','Muudan markkinamies','Kotoa pois','Siihen aikaan kun isä lampun osti','Vapautuva','Eräs äiti']:
  bid='WS:fi:'+title.replace(' ','_')
  if norm(title) in titles or bid in strings:continue
  try:
   rp,raw=fetch('https://fi.wikisource.org/w/api.php?'+urllib.parse.urlencode(dict(action='parse',page=title,prop='text',format='json',formatversion=2)),'WS_'+title.replace(' ','_')+'.json');h=json.loads(raw)['parse']['text'];ps=[html.unescape(re.sub('<[^>]+>','',v)) for v in re.findall(r'<p\b[^>]*>(.*?)</p>',h,re.S)];ps=[p for p in ps if len(p)>180 and len(p.split())>25]
   if sum(map(len,ps))<2500:
    links=list(dict.fromkeys(urllib.parse.unquote(v).replace('_',' ') for v in re.findall(r'href="/wiki/([^"#]+)"',h) if urllib.parse.unquote(v).replace('_',' ').startswith(title+':')))
    for j,ch in enumerate(links[:4]):
     assert norm(ch) not in titles and 'WS:fi:'+ch.replace(' ','_') not in strings
     cp,cb=fetch('https://fi.wikisource.org/w/api.php?'+urllib.parse.urlencode(dict(action='parse',page=ch,prop='text',format='json',formatversion=2)),'WS_'+title.replace(' ','_')+'_chapter'+str(j)+'.json');hh=json.loads(cb)['parse']['text'];ps += [html.unescape(re.sub('<[^>]+>','',v)) for v in re.findall(r'<p\b[^>]*>(.*?)</p>',hh,re.S) if len(re.sub('<[^>]+>','',v))>180]
   body='\n\n'.join(ps);c=collections.Counter(re.findall('[a-zåäö]+',body.lower()));assert len(body)>2500 and c['ja']>4*(c['och']+1) and c['että']>0
   bp=G/'books'/('FI'+str(len(books))+'.body.txt');bp.write_text(body);books.append(dict(book=bid,title=title,language='FI',role='development',url='https://fi.wikisource.org/wiki/'+urllib.parse.quote(title.replace(' ','_')),body=pin(bp),raw=pin(rp),paragraphs=len(ps),language_counts={k:c[k] for k in ('ja','että','hän','och')},genre='narrative prose',PG_aliases=[int(v) for v in re.findall(r'gutenberg.org/(?:etext|ebooks)/(\d+)',h)]));print('FI',title,len(body),flush=True)
   if len(books)==2:break
  except Exception as e:attempts.append(dict(book=bid,error=repr(e)));print('SKIP',title,repr(e),flush=True)
 assert len(books)==2,'TWO_FRESH_FINNISH_NARRATIVE_WORKS_REQUIRED'
 for bid in range(75122,75200):
  if bid in nums:continue
  try:
   rp,raw=fetch(f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt',f'PG{bid}.txt');s=raw.decode('utf-8-sig');lo=re.search(r'\*\*\* START OF .*?\*\*\*',s);hi=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert lo and hi;header=s[:lo.start()];assert re.search(r'^Language:\s*(.+)',header,re.M)[1].strip()=='English';title=re.search(r'^Title:\s*(.+)',header,re.M)[1].strip();assert norm(title) not in titles;assert not re.search('biograph|history|wonders|poem|poetry|journal|magazine|science|guide|dictionary|handbook|report|essays|manual|philosophy|bible|sermon|girlhood|boyhood|queen|king',title,re.I)
   assert not re.search('architecture|build|craft|electric|engineering|chemistry|mathematics',title,re.I)
   ps=[p for p in re.split(r'\n\s*\n',s[lo.end():hi.start()]) if len(p)>180 and len(p.split())>30];assert len(ps)>40;bp=G/'books'/f'PG{bid}.body.txt';bp.write_text('\n\n'.join(ps));books.append(dict(book=bid,title=title,language='EN',role='development',url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt',body=pin(bp),raw=pin(rp),paragraphs=len(ps),genre='narrative prose'));print('EN',bid,title,flush=True)
   if len(books)==4:break
  except Exception as e:attempts.append(dict(book=bid,error=repr(e)))
 assert len(books)==4 and sum(b['language']=='FI' for b in books)==2
 dump('SOURCES1249',dict(utc=utc(),books=books,attempts=attempts))
 dump('RESERVATIONS1249',dict(utc=utc(),books=books,audit=pin(G/'reservation_audit.json'),audit_commit=a['revision'],scope='Exact source ID and normalized whole title freshness; no independent-author or cross-catalog collection-disjointness claim. Two EN and two FI narrative development works; no held-back gate in this step.',no_plants=True,seeds=[1249000000000,1249099999999]))
 paths=['scripts/tc1245_sat.py','scripts/tc1245_fold.py','scripts/tc1245_model.py','scripts/tc1245_common.py','scripts/tc1245_controls.py','scripts/tk1234_oracle.py','scripts/tk1234_model.py','results/tcact_1245_20261110/ORACLE_matrix_fold1245.json','results/tcact_1245_20261110/PARTIAL_ACTION_ORACLE1245.json','results/cleanroom_1242_20261110/S3_CONTRACT_REPLAY1242.json','results/coreskel3_1225_20261109/SKELETON1225.json','scripts/tc2_1165_models.py','scripts/kc1152_models.py','scripts/rj1224_models.py','AGENTS.md']
 pins=[]
 for p in paths:
  b=subprocess.check_output(['git','show','3eadf6ec0:'+p]);assert (ROOT/p).read_bytes()==b;pins.append(dict(commit='3eadf6ec0',path=p,sha256=sha(b),bytes=len(b)))
  if Path(p).name in ('tc1245_sat.py','tc1245_fold.py','tc1245_model.py','tc1245_common.py'):(G/'frozen'/Path(p).name).write_bytes(b)
 dump('PINS1249',dict(utc=utc(),pins=pins))
 dump('PROTOCOL1249',dict(utc=utc(),solver1245='matrix + fold_words=True; no default channels, groups, or bidirectional addition; exact frozen1245 solver bytes, fixed_actions interface only',selection_reason='Inverse-transition graph adds entailed numeric action rows and contracts equivalent paths before lazy word gates; more informative than plain sparse observation activation, without default-channel overhead.',unknown_rule='Nested fixed letter indices [4,25,19,16,14,9,13,23,8,21,18,10,26,15,7,1,11,24,3,22,2,20,12,17,5,6]; alternates common letters with rare letters; excludes0(a), whose move is identity by definition. Same indices EN/FI; no postplant frequency selection.',unknown_order=[4,25,19,16,14,9,13,23,8,21,18,10,26,15,7,1,11,24,3,22,2,20,12,17,5,6],levels=[1,2,4,8,16],pilot_order='Start4; if pass test8 then16; if fail test2 then1 until pass. Both EN/FI must solve to pass pilot. Every untested lower level after a pass is also piloted for level comparison if budget allows.',cohort='At highest pilot-passing k, fresh2EN2FI +2paired isomorph-preserving nulls,600s/call; pilot-confirm next level and run fresh4+2 there. All outputs sealed before answers opened.',pilot_seconds=300,cohort_seconds=600,pilot_success='2/2 complete legal keys exact full re-encryption; plaintext fully supplied, so1027/1027 required.',success='>=3/4 at98%+certified equivalence, complete legal key and exact full re-encryption; conservative null rule:any legal null key fails. Since whole text supplied, output must match supplied1027characters.',blinding='Procedural input/answer files, not OS-blinded; solver input explicitly contains whole plaintext and known moves; answers contain hidden moves and are not opened for grading before sealing.',synthetic_only=True,stage4='Only powered all26unknown moves permits two freshTpilots; no gate/Eye call.',max_workers=2))
 ledger=(ROOT/'notes/IDEAS.md').read_text();fold=[]
 for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')) if (ROOT/'notes/pending').exists() else []:
  b=p.read_bytes();ledger+='\n\n<!-- FOLDED1249 '+str(p.relative_to(ROOT))+' '+sha(b)+' -->\n'+b.decode().replace('(../','(');p.unlink();fold.append(str(p.relative_to(ROOT)))
 summary='We are measuring how many missing letter moves the card solver can recover when the full practice text is supplied.\nWe reserved two new English stories and two new Finnish stories before making any practice puzzles.\nThe comparison will hide the same fixed mix of common and rare letter moves at each level.\nA second solver will be designed only after the first failures show where the search stalls.\nNo real Eye message will be fitted or decoded in this experiment.'
 (ROOT/'notes/IDEAS.md').write_text('<!-- BEGIN_DAILY_STEP1249 -->\n## Daily summary — November 10, 2026, step 1249\n\n'+summary+'\n<!-- END_DAILY_STEP1249 -->\n\n'+ledger);dump('LEDGER_FOLD1249',dict(paths=fold))
 (ROOT/'notes/TCWALL_20261110.md').write_text('# TCWALL — step1249, lane1\n\nStart2026-11-10T11:11:15Z; hard deadline15:11:15Z. Synthetic only, two solver workers maximum, all new bulk under generated/tw1249. Results pending.\n')
 subprocess.run([PY,'scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True);dump('STAGE0_1249',dict(utc=utc(),elapsed=clock('stage0_done')));checkpoint('Stage0 source reservations and frozen comparison',True)
if __name__=='__main__':main()
