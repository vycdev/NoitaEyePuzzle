"""TCDECK: frozen 1283 synthetic deck climb, seals, grading and replay."""
from td1292_common import *
from td1292_child import native_input,parse
import numpy as np
import urllib.request,urllib.parse,copy

defs(ROOT/'scripts/tq1283_model.py',{'train','lm_score','source','Union'},globals())
defs(ROOT/'scripts/rw1264_sources.py',{'norm','audit','fetch','available'},globals())

def native(args,timeout=120):
 clock('native_launch',solver=True,args=[str(v) for v in args[:2]])
 start=time.monotonic();child=subprocess.Popen([str(G/'search'),*map(str,args)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
 event('CHILDREN',dict(event='native_launch',pid=child.pid,timeout=timeout))
 try:
  out,err=child.communicate(timeout=timeout)
  assert child.returncode==0,(child.returncode,err)
  return out
 finally:
  if child.poll() is None:child.kill();child.communicate()
  event('CHILDREN',dict(event='native_reap',pid=child.pid,returncode=child.returncode,seconds=time.monotonic()-start))

def rebuild():
 clock('stage0_rebuild_before');old=read(ROOT/'results/tcladder_1283_20261110/v2/PROTOCOL.json')
 for row in old['pins']:assert pin(ROOT/row['path'])==row,('PIN_CHANGED',row['path'])
 for name in ('LM','sources'):assert pin(ROOT/old[name]['path'])==old[name]
 books=read(ROOT/old['sources']['path'])['books'];new=[]
 for i,b in enumerate(books):
  b=copy.deepcopy(b);src=ROOT/b['body']['path']
  if not src.exists():src=BASE/b['body']['path']
  assert hashlib.sha256(src.read_bytes()).hexdigest()==b['body']['sha256']
  dst=G/'books'/('pin'+str(i)+'.txt');dst.write_bytes(src.read_bytes());b['body']=pin(dst);new.append(b)
 dump('SOURCES',dict(books=new,scope='Pinned1283 training/heldout sources only; new plant reservations are separate.'))
 train();lm=read(R/'LM.json');oldlm=read(ROOT/old['LM']['path'])
 for b,o in zip(lm['models'],oldlm['models']):
  assert b['native_table']['sha256']==o['native_table']['sha256'],'LM_BINARY_CHANGED'
  assert b['heldout_bits_per_letter']==o['heldout_bits_per_letter']
  oldpath=BASE/o['tables']['path'];ref=np.load(oldpath);actual=np.load(ROOT/b['tables']['path'])
  for k in ref.files:assert np.array_equal(ref[k],actual[k])
 clock('compile',solver=True)
 subprocess.run(['clang++','-O3','-std=c++17','scripts/tq1283_search.cpp','-o',str(G/'search')],check=True,timeout=120)
 # The native program is rebuilt from the byte-pinned, unchanged C++ source.
 dump('PINS',dict(verified_utc=utc(),original_protocol=pin(ROOT/'results/tcladder_1283_20261110/v2/PROTOCOL.json'),inherited=old['pins'],binary=pin(G/'search'),native_LMs_equal=True,LM_arrays_equal=True,compiler=subprocess.check_output(['clang++','--version'],text=True).splitlines()[0]))
 # Explicitly requested old FI75 replay; no other old answers or outputs read.
 tag='replay29_fi75';oldtag='p29_fi_known75';records=[json.loads(x) for x in (ROOT/'results/tcladder_1283_20261110/v2/INPUTS.jsonl').read_text().splitlines()];rec=next(x for x in records if x['tag']==oldtag)
 for role,field in (('inputs','input'),('answers','answer')):
  src=BASE/rec[field]['path'];assert hashlib.sha256(src.read_bytes()).hexdigest()==rec[field]['sha256'];(G/role/(tag+'.json')).write_bytes(src.read_bytes())
 dump('REBUILD',dict(status='PASS',pins_verified=len(old['pins']),old_replay_input=rec['input'],old_replay_answer=rec['answer'],new_replay_tag=tag))
 clock('stage0_rebuild_after')

def make(tag,n,lang,seed,kind='plant',fraction=.75,index=0):
 b=[v for v in read(R/'RESERVATIONS1292.json')['books'] if v['language']==lang][index]
 assert pin(ROOT/b['body']['path'])==b['body'];pt,draws=source((ROOT/b['body']['path']).read_text(),seed,kind=='shuffled')
 key,tries=keygen(seed+10**13,n);ct=encrypt(pt,key,n);assert decrypt(ct,key,n)==pt
 p=dict(n=n,a=27,readers=readers(n),ciphertext=ct,crib=[[x if t<int(len(row)*fraction) else None for t,x in enumerate(row)] for row in pt],language=lang)
 ans=dict(key=key,plaintext=pt,seed=seed,law='L1249',book=b['id'],draw_offsets=draws,rejection_attempts=tries,kind=kind)
 write(G/'inputs'/(tag+'.json'),p);write(G/'answers'/(tag+'.json'),ans)
 event('INPUTS',dict(tag=tag,n=n,language=lang,kind=kind,fraction=fraction,book=b['id'],input=pin(G/'inputs'/(tag+'.json')),answer=pin(G/'answers'/(tag+'.json'))))
 return p,ans

def reserve():
 clock('sources_before');subprocess.run(['git','fetch','origin','main'],check=True,timeout=60);prior=audit();books=[];attempts=[]
 _,page=fetch('https://fi.wikisource.org/wiki/Luokka:Novellit','fi_category.html')
 seen_pages=set()
 for page_index in range(10):
  links=[html.unescape(v).split('#')[0] for v in re.findall(r'href="([^"]*pagefrom=[^"]*)"',page)]
  links=[v for v in links if v not in seen_pages]
  if not links:break
  link=links[0];seen_pages.add(link)
  parts=urllib.parse.urlsplit(link)
  url='https://fi.wikisource.org'+parts.path+'?'+urllib.parse.urlencode(urllib.parse.parse_qsl(parts.query))
  _,extra=fetch(url,'fi_category_next'+str(page_index)+'.html')
  page+='\n'+extra
 candidates=list(dict.fromkeys(html.unescape(urllib.parse.unquote(v[6:])).replace('_',' ') for v in re.findall(r'href="(/wiki/[^"#]+)"',page) if ':' not in urllib.parse.unquote(v[6:])))
 for title in reversed(candidates):
  if sum(b['language']=='fi' for b in books)==5:break
  if not available(title,prior) or title=='Etusivu':continue
  try:
   u='https://fi.wikisource.org/wiki/'+urllib.parse.quote(title.replace(' ','_'));p,h=fetch(u,'WS_'+hashlib.sha256(title.encode()).hexdigest()[:12]+'.html')
   aliases=sorted(set(map(int,re.findall(r'gutenberg.org/(?:etext/|ebooks/|files/|cache/epub/)(\d+)',h))))
   assert not set(aliases)&set(prior['numeric']),'PG_ALIAS_USED'
   links=sorted(set(html.unescape(v) for v in re.findall(r'href="([^"]+)"',h) if any(z in v for z in ('gutenberg.org','runeberg.org'))));assert all(norm(v) not in prior['strings'] for v in links),'LINKED_ALIAS_USED'
   ps=[html.unescape(re.sub('<[^>]+>','',v)).strip() for v in re.findall(r'<p\b[^>]*>(.*?)</p>',h,re.S)];ps=[v for v in ps if len(v)>160 and len(v.split())>25];body='\n\n'.join(ps)+'\n';assert len(normalize(body))>=12000,'SHORT'
   counts=collections.Counter(re.findall('[a-zåäö]+',body.lower()));assert counts['ja']>=10 and counts['ja']>3*counts['och'],'NOT_FI'
   i=sum(b['language']=='fi' for b in books);bp=G/'books'/f'new_fi{i}.txt';bp.write_text(body)
   books.append(dict(id='WS:fi:'+title.replace(' ','_'),title=title,language='fi',url=u,raw=pin(p),body=pin(bp),PG_aliases=aliases,provider_links=links,index=i,role='dev' if i<3 else 'fresh'))
   print('RESERVED',title,flush=True)
  except Exception as e:attempts.append(dict(title=title,error=str(e)));print('SKIP_FI',title,str(e),flush=True)
 assert sum(b['language']=='fi' for b in books)>=3,'NEED_THREE_FI'
 for bid in range(76600,77000):
  if sum(b['language']=='en' for b in books)==5:break
  if bid in prior['numeric']:continue
  try:
   u=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';p,s=fetch(u,f'PG{bid}.txt')
   lo=re.search(r'\*\*\* START OF .*?\*\*\*',s);hi=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert lo and hi,'NO_MARKERS';head=s[:lo.start()]
   assert re.search(r'^Language:\s*(.+)',head,re.M)[1].strip()=='English','NOT_EN'
   title=re.search(r'^Title:\s*(.+)',head,re.M)[1].strip();assert available(title,prior),'TITLE_USED'
   assert not re.search(r'poem|magazine|journal|history|manual|science|guide|dictionary|report|essays|biograph|papers|how to|craft|vol\.',title,re.I),'NOT_PROSE'
   mp,mh=fetch(f'https://www.gutenberg.org/ebooks/{bid}',f'PG{bid}_metadata.html');subs=[html.unescape(re.sub('<[^>]+>','',v)).strip() for v in re.findall(r'<a[^>]*href="/ebooks/subject/[^>]*>(.*?)</a>',mh,re.S)]
   assert any(re.search('fiction|stories',v,re.I) for v in subs),'NOT_NARRATIVE';body=s[lo.end():hi.start()];assert len(normalize(body))>=12000,'SHORT'
   i=sum(b['language']=='en' for b in books);bp=G/'books'/f'new_en{i}.txt';bp.write_text(body)
   books.append(dict(id='PG:'+str(bid),title=title,language='en',url=u,raw=pin(p),body=pin(bp),metadata=pin(mp),PG_aliases=[bid],subjects=subs,index=i,role='dev' if i<3 else 'fresh'));print('RESERVED',bid,title,flush=True)
  except Exception as e:attempts.append(dict(id=bid,error=str(e)));print('SKIP_EN',bid,str(e),flush=True)
 assert sum(b['language']=='en' for b in books)>=3,'NEED_THREE_EN'
 assert len(set(norm(b['title']) for b in books))==len(books)
 dump('RESERVATIONS1292',dict(books=books,attempts=attempts,audit_revision=prior['revision'],audit_files=len(prior['files']),audit_bulk=pin(G/'source_audit.json'),scope='Unused exact provider IDs, normalized titles, visible PG/Runeberg aliases; 3 source-disjoint dev works per language, 2 further works per language reserved for conditional fresh tests. All independent from frozen1283 training and heldout works.'))
 clock('sources_after')

def launch_batch(tags,background=None):
 assert len(tags)<=2;children=[]
 for tag in tags:
  elapsed=clock('launch_'+tag,solver=True);assert LIMIT-elapsed>CAP+300,'CLOSEOUT_RESERVE'
  ip=G/'inputs'/(tag+'.json');op=G/'outputs'/(tag+'.json');assert not op.exists()
  fd=op.with_suffix('.log').open('w');start=time.monotonic();env=os.environ.copy();env['TQ1283_STARTED_MONO']=str(start)
  child=subprocess.Popen([PY,'-B','scripts/td1292_child.py',str(ip),str(op),str(CAP)],stdout=fd,stderr=subprocess.STDOUT,env=env)
  children.append(dict(tag=tag,child=child,fd=fd,start=start,op=op,reason=None));event('CHILDREN',dict(event='launch',tag=tag,pid=child.pid,cap=CAP))
 try:
  if background:background()
  while any(c['child'].poll() is None for c in children):
   for c in children:
    if c['child'].poll() is None and time.monotonic()-c['start']>=CAP and not c['reason']:c['reason']='STRICT_INCLUSIVE_CAP';c['child'].terminate()
   time.sleep(1)
  rows=[]
  for c in children:
   rc=c['child'].wait();c['fd'].close();op=c['op']
   if rc or not op.exists() or c['reason']:
    if op.exists():op.rename(op.with_suffix('.uncredited.json'))
    write(op,dict(status='CAPPED',reason=c['reason'] or 'CHILD_ERROR',returncode=rc,seconds=time.monotonic()-c['start'],certificate=False))
   row=dict(tag=c['tag'],pid=c['child'].pid,returncode=rc,reason=c['reason'],output=pin(op),log=pin(op.with_suffix('.log')));rows.append(row);event('CHILDREN',dict(event='reap',**row))
 finally:
  for c in children:
   if c['child'].poll() is None:
    # The inherited smoother catches TimeoutError, including its first TERM.
    # A second TERM after it unwinds interrupts the native wait and reaps it.
    c['child'].terminate()
    try:c['child'].wait(timeout=3)
    except subprocess.TimeoutExpired:
     c['child'].terminate()
     try:c['child'].wait(timeout=30)
     except subprocess.TimeoutExpired:c['child'].kill();c['child'].wait()
   c['fd'].close()
 name='SEAL_'+'_'.join(tags);dump(name,dict(sealed_utc=utc(),rows=rows));return name

def evalkey(p,key,tag):
 stem=G/'tmp'/('eval_'+tag);native_input(p,str(stem)+'.in');Path(str(stem)+'.warm').write_text(' '.join(map(str,key['q']+sum(key['T'],[]))))
 native([str(stem)+'.in',G/f'lm_{p["language"]}.bin',str(stem)+'.out',0,1283,str(stem)+'.warm'],timeout=20)
 return parse(str(stem)+'.out')

def grade(tags,seal):
 seals=read(R/(seal+'.json'));assert [s['tag'] for s in seals['rows']]==tags;rows=[]
 for tag,s in zip(tags,seals['rows']):
  assert pin(G/'outputs'/(tag+'.json'))==s['output'];p=read(G/'inputs'/(tag+'.json'));ans=read(G/'answers'/(tag+'.json'));out=read(G/'outputs'/(tag+'.json'))
  row=dict(tag=tag,p=p['n'],language=p['language'],known_letters=sum(x is not None for r in p['crib'] for x in r),seconds=out['seconds'],certified=False,success=False,seal=seal,characters_correct=None,names_correct=None,kind=ans.get('kind','replay'))
  if 'key' in out:
   physical=certificate(p,out['key'],out['plaintext']);assert physical==out['certificate'];correct=sum(x==y for r,t in zip(ans['plaintext'],out['plaintext']) for x,y in zip(r,t));names=sum(x==y for x,y in zip(ans['key']['q'],out['key']['q']))
   lm=lm_score(out['plaintext'],p['language']);assert abs(lm-out['lm'])<1e-7;oracle=evalkey(p,ans['key'],tag);assert certificate(p,oracle['key'],oracle['plaintext']);assert oracle['plaintext']==ans['plaintext']
   # Independently recover the *selected objective*, including invalid projections.
   observed=evalkey(p,out['key'],'selected_'+tag);assert observed['plaintext']==out['plaintext'];assert abs(observed['objective']-out['objective'])<1e-7
   row.update(characters_correct=correct,names_correct=names,legal_key=legal(out['key'],p['n']),certified=physical,success=physical and correct>=1007,residual_equivalence_certified=physical,reader_hits=out['reader_hits'],crib_hits=out['crib_hits'],proposals=out['proposals'],selected_at_seconds=out['selected_at_native_seconds'],selected_LM=lm,true_LM=oracle['lm'],selected_objective=out['objective'],true_objective=oracle['objective'],true_minus_selected_objective=oracle['objective']-out['objective'])
   warm=G/'outputs'/(tag+'.warm')
   if warm.exists():
    vals=list(map(int,warm.read_text().split()));n=p['n'];wk=dict(q=vals[:n],T=[vals[n+j*n:n+(j+1)*n] for j in range(27)]);we=evalkey(p,wk,'warm_'+tag)
    row['warm']=dict(names_correct=sum(x==y for x,y in zip(wk['q'],ans['key']['q'])),reader_hits=we['reader_hits'],crib_hits=we['crib_hits'],objective=we['objective'],move_rows_exact=sum(x==y for x,y in zip(wk['T'],ans['key']['T'])),certified=certificate(p,wk,we['plaintext']))
   row['diagnosis']='PASS' if row['success'] else 'SEARCH_CONSTRAINT_FAILURE_INVALID_PROJECTION' if not physical else 'MODEL_RANKING_FAILURE' if lm>oracle['lm'] else 'SEARCH_FAILURE_TRUE_SCORES_HIGHER'
   row['valid_readable_output']=physical and row['kind']!='shuffled' and row['success']
  rows.append(row)
 dump('GRADE_'+'_'.join(tags),dict(graded_utc=utc(),seal=seal,rows=rows));return rows

def controls():
 clock('stage0_controls_before');rows=[]
 for n in (29,43,59,83):
  rng=random.Random(129200000+n);key,_=keygen(1292000000+n,n);pt=[[rng.randrange(27) for _ in range(m)] for m in L];p=dict(n=n,a=27,readers=readers(n),ciphertext=encrypt(pt,key,n),crib=[[None]*m for m in L],language='en')
  assert decrypt(p['ciphertext'],key,n)==pt and certificate(p,key,pt)
  out=evalkey(p,key,'control'+str(n));assert out['plaintext']==pt and certificate(p,out['key'],out['plaintext'])
  # Supply exact names and moves as probability-one tables to the unchanged
  # exhaustive maximum-weight rounder, then certify all9 physical messages.
  Q=np.full((n,n),1e-12);T=np.full((27,n,n),1e-12)
  for r,g in enumerate(key['q']):Q[g,r]=1
  for j,t in enumerate(key['T']):T[j,np.arange(n),t]=1
  ip=G/'tmp'/f'true_round{n}.txt';op=ip.with_suffix('.warm');ip.write_text(' '.join(map(str,[n,27,*readers(n),*Q.ravel(),*T.ravel()])))
  start=time.monotonic();native(['--round',ip,op],timeout=120);roundsecs=time.monotonic()-start;vals=list(map(int,op.read_text().split()));rounded=dict(q=vals[:n],T=[vals[n+j*n:n+(j+1)*n] for j in range(27)])
  assert rounded==key and certificate(p,rounded,pt)
  bad=dict(p);bad['ciphertext']=[r[:] for r in p['ciphertext']];bad['ciphertext'][0][0]=(bad['ciphertext'][0][0]+1)%n;assert not certificate(bad,key,pt)
  rows.append(dict(p=n,known_key_roundtrip=True,native_decode=True,exact_rounding_same_key=True,independent_certificate=True,rounding_seconds=roundsecs,characters=1027,reset_fault_rejected=True))
 # Tiny exhaustive check remains the pinned native self-test.
 tiny=json.loads(native(['--selftest'],timeout=180));assert tiny['status']=='PASS'
 dump('CONTROLS',dict(status='PASS',rows=rows,tiny=tiny));clock('stage0_controls_after')

def freeze():
 dump('PROTOCOL',dict(frozen_utc=utc(),start_utc=START.isoformat(),task_limit_seconds=LIMIT,inclusive_case_seconds=CAP,workers=2,deck_sizes=[43,59,83],excluded_deck=41,known_fraction=.75,known_count=766,reader_rule='floor(p*j/27), except3*j at83',law='unchanged1283 L1249 reset deck, emit then advance+1 then identity/3cycle/two swaps; letter0 identity; all729 no-double constraints',LM='unchanged1283 v2 fourgram tables, regenerated binary equality checked',source='unchanged1283 A27 normalize, opening tree, S3 copy projection and2 edits; unused alias-checked works',solver='unchanged1283 C++ source,120s/480-iteration prefix proposal, exhaustive legal rounding, remaining-budget annealer; no names supplied',dev_seed='1292000000000+1000*p+language_index(EN0/FI1)',null_seed='1292000100000+1000*p+language_index',fresh_seed='1292000200000+1000*p+i (0,1EN;2,3FI;10,11shuffle)',stop='stop climbing at first deck with both languages failing; at first non-bilingual-pass run both whole-text rungs; matched shuffled nulls at largest passing deck. If no new deck passes use validated29 baseline nulls.',fresh='only if some p>=43 passes both languages:4plants and2 shuffled nulls, all6 outputs sealed before grading; >=3/4 plus0 legal null decodes',pass_rule='>=1007/1027 correct, legal key, independent all9 re-encryption and exact physical decode; residual differences certified by same-ciphertext legal witness',pins=[pin(ROOT/f'scripts/td1292_{x}.py') for x in ('common','child','run')],inherited=read(R/'PINS.json'),sources=pin(R/'RESERVATIONS1292.json'),sealing='procedural separation; no claim of OS blinding; solver input excludes seeds/source/key/answers',scope='synthetic only, no Eye access or owner-gate credit; no model exclusions from capped search'))

def campaign(resume=False):
 clock('stage0_before')
 # The requested historical replay occupies one worker; source fetching and
 # controls use at most the second numerical worker.
 if resume:
  assert read(R/'CONTROLS.json')['status']=='PASS' and read(R/'REBUILD.json')['status']=='PASS'
  tag='replay29_fi75_clean'
  for role in ('inputs','answers'):(G/role/(tag+'.json')).write_bytes((G/role/'replay29_fi75.json').read_bytes())
  freeze();seal=launch_batch([tag]);rows=grade([tag],seal)
 else:
  rebuild()
  def background():reserve();controls();freeze()
  tag='replay29_fi75';seal=launch_batch([tag],background=background);rows=grade([tag],seal)
 dump('SUMMARY',dict(rows=rows))
 assert rows[0]['success'],'REPLAY29_FI75_FAILED'
 dump('STAGE0',dict(status='PASS',finished_utc=utc(),replay=rows[0],controls=read(R/'CONTROLS.json')));clock('stage0_after');checkpoint('stage0 pins, round trips, rounding and FI75 replay pass')
 failing=None;both=[];largest_any=29
 for ix,n in enumerate((43,59,83)):
  clock('stage1_before_deck',p=n);tags=[]
  for i,lang in enumerate(('en','fi')):
   tag=f'p{n}_{lang}_75';make(tag,n,lang,1292000000000+1000*n+i,index=ix);tags.append(tag)
  seal=launch_batch(tags);rr=grade(tags,seal);rows+=rr;dump('SUMMARY',dict(rows=rows));clock('stage1_after_deck',p=n);checkpoint('75 percent deck '+str(n))
  if any(r['success'] for r in rr):largest_any=n
  if all(r['success'] for r in rr):both.append(n)
  elif failing is None:failing=n
  if not any(r['success'] for r in rr):break
 if failing is not None:
  clock('stage1_whole_text_before',p=failing);tags=[]
  for lang in ('en','fi'):
   base=f'p{failing}_{lang}_75';tag=f'p{failing}_{lang}_100';p=read(G/'inputs'/(base+'.json'));ans=read(G/'answers'/(base+'.json'));p['crib']=ans['plaintext'];write(G/'inputs'/(tag+'.json'),p);write(G/'answers'/(tag+'.json'),ans);tags.append(tag)
  seal=launch_batch(tags);rows+=grade(tags,seal);dump('SUMMARY',dict(rows=rows));clock('stage1_whole_text_after');checkpoint('whole-text diagnostic at first failing deck')
 # Matched shuffled corpus controls, at largest deck with any passing language.
 clock('stage1_nulls_before',p=largest_any);tags=[];ix=(29,43,59,83).index(largest_any)-1;ix=max(0,ix)
 for i,lang in enumerate(('en','fi')):
  tag=f'p{largest_any}_{lang}_shuffle75';make(tag,largest_any,lang,1292000100000+1000*largest_any+i,kind='shuffled',index=ix);tags.append(tag)
 seal=launch_batch(tags);nulls=grade(tags,seal);rows+=nulls;dump('SUMMARY',dict(rows=rows));clock('stage1_nulls_after');checkpoint('matched shuffled corpus nulls at largest passing deck')
 fresh=[]
 if both:
  n=max(both);clock('stage2_before',p=n)
  # This second freeze precedes the fresh plants and seals settings at the
  # largest bilingual development pass; all6 outputs precede any fresh grade.
  dump('FRESH_FREEZE',dict(frozen_utc=utc(),p=n,protocol=pin(R/'PROTOCOL.json'),code=[pin(ROOT/f'scripts/td1292_{x}.py') for x in ('common','child','run')],plant_count=4,null_count=2,seeds='asPROTOCOL',pass_rule='>=3/4 plants,0/2 legal shuffled null decodes'))
  specs=[(i,'en' if i<2 else 'fi','plant',3+i%2) for i in range(4)]+[(10,'en','shuffled',3),(11,'fi','shuffled',3)];tags=[]
  for i,lang,kind,index in specs:
   tag=f'fresh{n}_{i}';make(tag,n,lang,1292000200000+1000*n+i,kind=kind,index=index);tags.append(tag)
  seals=[launch_batch(tags[i:i+2]) for i in range(0,6,2)]
  for i,seal in zip(range(0,6,2),seals):fresh+=grade(tags[i:i+2],seal)
  rows+=fresh;dump('SUMMARY',dict(rows=rows));clock('stage2_after');checkpoint('fresh sealed largest bilingual passing deck')
 dump('STAGES',dict(stage0='PASS',stage1='COMPLETE',stage2='COMPLETE' if both else 'NOT_ELIGIBLE_NO_BILINGUAL_P43_PLUS_PASS',largest_bilingual_dev_deck=max(both) if both else 29,largest_any_dev_deck=largest_any,first_failing_deck=failing,fresh_plant_passes=sum(r['success'] for r in fresh[:4]),fresh_plant_count=min(4,len(fresh)),fresh_legal_nulls=sum(r['certified'] for r in fresh[4:]),dev_legal_nulls=sum(r['certified'] for r in nulls),owner_gate_credit=0))
 clock('campaign_complete')

if __name__=='__main__':
 try:campaign('--resume-stage0' in sys.argv)
 except BaseException as e:
  dump('ERROR',dict(utc=utc(),type=type(e).__name__,reason=str(e)));raise
